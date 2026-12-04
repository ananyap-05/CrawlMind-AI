import React, { useState, useEffect, useRef } from 'react';
import Navbar from './components/Navbar';
import DashboardView from './views/DashboardView';
import NewResearchView from './views/NewResearchView';
import CrawlStudioView from './views/CrawlStudioView';
import IntelligenceView from './views/IntelligenceView';
import ReportView from './views/ReportView';
import BenchmarkPanel from './components/BenchmarkPanel';
import { TelemetrySocket } from './services/websocket';
import { fetchJob } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard', 'new_research', 'studio', 'benchmarks'
  const [currentSession, setCurrentSession] = useState(null);
  const [currentJob, setCurrentJob] = useState(null);
  const [wsStatus, setWsStatus] = useState('connecting');
  
  // Real-time live crawler states
  const [liveTelemetry, setLiveTelemetry] = useState(null);
  const [liveWorkers, setLiveWorkers] = useState({});
  const [liveEvents, setLiveEvents] = useState([]);
  
  const socketRef = useRef(null);

  useEffect(() => {
    // Initialize WebSocket connection for live studio telemetry
    const socket = new TelemetrySocket(
      null, // uses window.location host via Vite proxy
      (event) => {
        const { type, data } = event;
        
        // Record event in live stream buffer (keep last 50)
        setLiveEvents((prev) => [event, ...prev.slice(0, 49)]);

        if (type === 'worker_busy') {
          setLiveWorkers((prev) => ({
            ...prev,
            [data.worker_id]: {
              id: data.worker_id,
              status: 'busy',
              url: data.url,
              domain: data.domain
            }
          }));
        } else if (type === 'worker_idle') {
          setLiveWorkers((prev) => ({
            ...prev,
            [data.worker_id]: {
              ...(prev[data.worker_id] || {}),
              status: 'idle',
              url: null
            }
          }));
        } else if (type === 'url_completed') {
          if (data.telemetry) {
            setLiveTelemetry(data.telemetry);
          }
          if (data.worker_id) {
            setLiveWorkers((prev) => ({
              ...prev,
              [data.worker_id]: {
                ...(prev[data.worker_id] || {}),
                status: 'idle',
                response_time_ms: data.response_time_ms
              }
            }));
          }
        }
      },
      (status) => setWsStatus(status)
    );

    socket.connect();
    socketRef.current = socket;

    return () => socket.disconnect();
  }, []);

  const handleCrawlStarted = (session, job) => {
    setCurrentSession(session);
    setCurrentJob(job);
    setActiveTab('studio');
  };

  const handleSelectSession = async (session) => {
    setCurrentSession(session);
    // Find latest job for session if available
    try {
      const job = session.jobs?.[0];
      if (job) {
        const freshJob = await fetchJob(job.id);
        setCurrentJob(freshJob);
      }
    } catch (err) {
      console.warn('Could not load session job:', err);
    }
    setActiveTab('studio');
  };

  return (
    <div className="min-h-screen bg-[#0B0F19] text-slate-100 flex flex-col font-sans">
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        wsStatus={wsStatus}
      />

      <main className="flex-1">
        {activeTab === 'dashboard' && (
          <DashboardView
            onSelectSession={handleSelectSession}
            onNewResearch={() => setActiveTab('new_research')}
          />
        )}

        {activeTab === 'new_research' && (
          <NewResearchView onCrawlStarted={handleCrawlStarted} />
        )}

        {activeTab === 'studio' && (
          <CrawlStudioView
            currentSession={currentSession}
            currentJob={currentJob}
            liveTelemetry={liveTelemetry}
            liveWorkers={liveWorkers}
            liveEvents={liveEvents}
          />
        )}

        {activeTab === 'intelligence' && (
          <IntelligenceView
            currentSession={currentSession}
            onOpenStudio={() => setActiveTab('studio')}
            onOpenReport={() => setActiveTab('report')}
          />
        )}

        {activeTab === 'report' && (
          <ReportView
            currentSession={currentSession}
            onBackToStudio={() => setActiveTab('studio')}
          />
        )}

        {activeTab === 'benchmarks' && (
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <BenchmarkPanel />
          </div>
        )}
      </main>

      <footer className="border-t border-gray-800/80 py-6 text-center text-xs text-gray-500">
        <p>CrawlMind AI • B.Tech Operating Systems Mini Project • Multithreaded Concurrency & Research Intelligence</p>
      </footer>
    </div>
  );
}
