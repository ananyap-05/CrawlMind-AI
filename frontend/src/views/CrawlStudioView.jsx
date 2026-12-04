import React, { useState, useEffect } from 'react';
import { Play, Pause, Square, Activity, RefreshCw, Clock, Globe, FileText, CheckCircle2, AlertCircle, Database } from 'lucide-react';
import WorkerStudio from '../components/WorkerStudio';
import LiveUrlTable from '../components/LiveUrlTable';
import { pauseCrawl, resumeCrawl, stopCrawl, fetchJob, fetchJobUrls, fetchJobContent } from '../services/api';

export default function CrawlStudioView({ currentSession, currentJob, liveTelemetry, liveWorkers, liveEvents }) {
  const [job, setJob] = useState(currentJob);
  const [urls, setUrls] = useState([]);
  const [contents, setContents] = useState([]);
  const [activeTab, setActiveTab] = useState('workers'); // 'workers', 'urls', 'content'
  const [isActionLoading, setIsActionLoading] = useState(false);

  // Poll for latest DB URLs and contents
  const refreshData = async () => {
    if (!job?.id) return;
    try {
      const [updatedJob, urlList, contentList] = await Promise.all([
        fetchJob(job.id),
        fetchJobUrls(job.id),
        fetchJobContent(job.id)
      ]);
      setJob(updatedJob);
      setUrls(urlList);
      setContents(contentList);
    } catch (err) {
      console.error('Error refreshing crawl studio:', err);
    }
  };

  useEffect(() => {
    refreshData();
    const interval = setInterval(refreshData, 3000);
    return () => clearInterval(interval);
  }, [job?.id]);

  const handlePause = async () => {
    if (!job?.id) return;
    setIsActionLoading(true);
    try {
      await pauseCrawl(job.id);
      setJob((prev) => ({ ...prev, status: 'paused' }));
    } catch (err) {
      alert(err.message);
    } finally {
      setIsActionLoading(false);
    }
  };

  const handleResume = async () => {
    if (!job?.id) return;
    setIsActionLoading(true);
    try {
      await resumeCrawl(job.id);
      setJob((prev) => ({ ...prev, status: 'running' }));
    } catch (err) {
      alert(err.message);
    } finally {
      setIsActionLoading(false);
    }
  };

  const handleStop = async () => {
    if (!job?.id) return;
    if (!confirm('Are you sure you want to stop this crawling session?')) return;
    setIsActionLoading(true);
    try {
      await stopCrawl(job.id);
      setJob((prev) => ({ ...prev, status: 'stopped' }));
    } catch (err) {
      alert(err.message);
    } finally {
      setIsActionLoading(false);
    }
  };

  if (!job) {
    return (
      <div className="max-w-4xl mx-auto py-16 px-4 text-center">
        <Activity className="w-12 h-12 text-purple-400 mx-auto mb-4 animate-bounce" />
        <h2 className="font-heading font-bold text-xl text-white">No Active Crawl Session Selected</h2>
        <p className="text-xs text-gray-400 mt-2">Create a new research workspace to launch the multithreaded studio.</p>
      </div>
    );
  }

  const isRunning = job.status === 'running';
  const isPaused = job.status === 'paused';

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      {/* Studio Command Header */}
      <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <span className={`w-2.5 h-2.5 rounded-full ${isRunning ? 'bg-emerald-400 animate-ping' : isPaused ? 'bg-amber-400' : 'bg-gray-500'}`} />
            <h1 className="font-heading font-extrabold text-xl text-white tracking-tight">
              {currentSession?.title || 'Live Crawling Studio'}
            </h1>
            <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-purple-500/20 text-purple-300 border border-purple-500/30 uppercase">
              {job.status}
            </span>
          </div>
          <p className="text-xs text-gray-400 mt-1 max-w-2xl truncate">
            {currentSession?.user_query || 'Executing concurrent web extraction with real-time OS thread pool telemetry.'}
          </p>
        </div>

        {/* Playback Controls (Operating Systems Primitives in Action) */}
        <div className="flex items-center gap-2">
          {isRunning ? (
            <button
              onClick={handlePause}
              disabled={isActionLoading}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-amber-500/20 text-amber-300 hover:bg-amber-500/30 border border-amber-500/30 text-xs font-semibold transition-all disabled:opacity-50"
            >
              <Pause className="w-4 h-4" />
              Pause Workers
            </button>
          ) : isPaused ? (
            <button
              onClick={handleResume}
              disabled={isActionLoading}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-emerald-500/20 text-emerald-300 hover:bg-emerald-500/30 border border-emerald-500/30 text-xs font-semibold transition-all disabled:opacity-50"
            >
              <Play className="w-4 h-4" />
              Resume Threads
            </button>
          ) : null}

          {job.status !== 'stopped' && job.status !== 'completed' && (
            <button
              onClick={handleStop}
              disabled={isActionLoading}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-rose-500/20 text-rose-300 hover:bg-rose-500/30 border border-rose-500/30 text-xs font-semibold transition-all disabled:opacity-50"
            >
              <Square className="w-4 h-4" />
              Stop Job
            </button>
          )}

          <button
            onClick={refreshData}
            className="p-2 rounded-xl bg-gray-800 text-gray-300 hover:text-white transition-all"
            title="Refresh DB Data"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Real-Time Telemetry Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="rounded-xl bg-[#111827] border border-gray-800 p-4">
          <span className="text-[10px] text-gray-400 uppercase tracking-wider font-medium">Pages Crawled</span>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="font-heading font-bold text-2xl text-emerald-400">{job.total_crawled}</span>
            <span className="text-xs text-gray-500">/ {currentSession?.budget?.max_pages || 25} budget</span>
          </div>
        </div>

        <div className="rounded-xl bg-[#111827] border border-gray-800 p-4">
          <span className="text-[10px] text-gray-400 uppercase tracking-wider font-medium">Throughput Speed</span>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="font-heading font-bold text-2xl text-cyan-400">
              {liveTelemetry?.pages_per_minute || 0}
            </span>
            <span className="text-xs text-gray-500">pages / min</span>
          </div>
        </div>

        <div className="rounded-xl bg-[#111827] border border-gray-800 p-4">
          <span className="text-[10px] text-gray-400 uppercase tracking-wider font-medium">Avg Request Latency</span>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="font-heading font-bold text-2xl text-purple-400">
              {liveTelemetry?.avg_response_time_ms || 0}
            </span>
            <span className="text-xs text-gray-500">ms</span>
          </div>
        </div>

        <div className="rounded-xl bg-[#111827] border border-gray-800 p-4">
          <span className="text-[10px] text-gray-400 uppercase tracking-wider font-medium">Thread Concurrency</span>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="font-heading font-bold text-2xl text-indigo-400">
              {liveTelemetry?.active_workers || 0}
            </span>
            <span className="text-xs text-gray-500">active of {job.worker_count}</span>
          </div>
        </div>
      </div>

      {/* Navigation Sub-Tabs */}
      <div className="flex items-center gap-2 border-b border-gray-800 pb-2">
        <button
          onClick={() => setActiveTab('workers')}
          className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all flex items-center gap-2 ${
            activeTab === 'workers' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <Activity className="w-4 h-4" />
          Worker Thread Pool
        </button>

        <button
          onClick={() => setActiveTab('urls')}
          className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all flex items-center gap-2 ${
            activeTab === 'urls' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <Globe className="w-4 h-4" />
          URL Queue Feed ({urls.length})
        </button>

        <button
          onClick={() => setActiveTab('content')}
          className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all flex items-center gap-2 ${
            activeTab === 'content' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <FileText className="w-4 h-4" />
          Extracted Page Contents ({contents.length})
        </button>
      </div>

      {/* Tab Panels */}
      {activeTab === 'workers' && (
        <WorkerStudio workers={liveWorkers} workerCount={job.worker_count} />
      )}

      {activeTab === 'urls' && (
        <LiveUrlTable urls={urls} />
      )}

      {activeTab === 'content' && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-4">
          <div className="flex items-center justify-between mb-2">
            <div>
              <h3 className="font-heading font-semibold text-base text-white">Extracted & Verified Webpage Content</h3>
              <p className="text-xs text-gray-400">Cleaned semantic text with SHA-256 duplicate detection hashes</p>
            </div>
          </div>

          {contents.length === 0 ? (
            <p className="text-center text-xs text-gray-500 py-10">No pages extracted yet. Active workers are fetching URLs.</p>
          ) : (
            <div className="space-y-4">
              {contents.map((item) => (
                <div key={item.id} className="rounded-xl bg-gray-900/60 border border-gray-800 p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <h4 className="font-heading font-bold text-sm text-cyan-300">{item.title || 'Untitled Page'}</h4>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-gray-800 text-gray-400">
                      HTTP {item.http_status} • {item.word_count} words • {item.response_time_ms} ms
                    </span>
                  </div>
                  <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-xs text-purple-400 hover:underline block truncate">
                    {item.url}
                  </a>
                  <p className="text-xs text-gray-300 font-sans leading-relaxed line-clamp-3 bg-black/20 p-3 rounded-lg border border-gray-800/40">
                    {item.clean_text_snippet}
                  </p>
                  <div className="flex items-center justify-between pt-2 text-[10px] text-gray-500 font-mono">
                    <span>SHA-256: {item.content_hash.slice(0, 24)}...</span>
                    <span>Crawled: {new Date(item.crawled_at).toLocaleTimeString()}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
