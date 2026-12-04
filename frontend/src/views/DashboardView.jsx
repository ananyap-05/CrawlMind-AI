import React, { useEffect, useState } from 'react';
import { Compass, Network, Activity, FileText, CheckCircle2, ArrowRight, ShieldCheck, Database, Cpu } from 'lucide-react';
import MetricCard from '../components/MetricCard';
import { fetchStats, fetchSessions } from '../services/api';

export default function DashboardView({ onSelectSession, onNewResearch }) {
  const [stats, setStats] = useState({
    total_sessions: 0,
    total_discovered_urls: 0,
    total_crawled_pages: 0,
    active_jobs: 0,
  });
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [statsData, sessionsData] = await Promise.all([fetchStats(), fetchSessions()]);
        setStats(statsData);
        setSessions(sessionsData);
      } catch (err) {
        console.error('Error fetching dashboard data:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
    const interval = setInterval(loadData, 4000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="space-y-8 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Hero Welcome Banner */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-purple-950/40 via-[#111827] to-cyan-950/40 border border-purple-500/20 p-8 glow-violet">
        <div className="relative z-10 max-w-2xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/10 border border-purple-500/30 text-purple-300 text-xs font-semibold mb-3">
            <span className="w-2 h-2 rounded-full bg-purple-400 animate-pulse" />
            Operating Systems Concurrency + AI Intelligence
          </div>
          <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-white tracking-tight leading-tight">
            Autonomous Multithreaded Web Crawling Engine
          </h1>
          <p className="mt-3 text-sm text-gray-300 leading-relaxed">
            Experience high-throughput concurrent crawling with Python ThreadPoolExecutor, atomic mutex locking, instant crash recovery, and autonomous research intelligence.
          </p>

          <div className="mt-6 flex flex-wrap gap-3">
            <button
              onClick={onNewResearch}
              className="px-5 py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white text-xs font-semibold shadow-lg shadow-purple-600/30 transition-all flex items-center gap-2"
            >
              Start New Research Session
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Subtle decorative background graphic */}
        <div className="absolute right-0 top-0 bottom-0 w-1/3 opacity-10 pointer-events-none flex items-center justify-center">
          <Network className="w-96 h-96 text-purple-400" />
        </div>
      </div>

      {/* Live Metric Cards (Actual Backend Data) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        <MetricCard
          title="Research Sessions"
          value={stats.total_sessions}
          subtitle="Persistent research tasks"
          icon={Compass}
          color="violet"
        />
        <MetricCard
          title="URLs Discovered"
          value={stats.total_discovered_urls}
          subtitle="Across all crawl queues"
          icon={Network}
          color="cyan"
        />
        <MetricCard
          title="Pages Crawled"
          value={stats.total_crawled_pages}
          subtitle="Cleaned & SHA-256 hashed"
          icon={CheckCircle2}
          color="emerald"
        />
        <MetricCard
          title="Active Concurrency"
          value={stats.active_jobs > 0 ? `${stats.active_jobs} Jobs Active` : 'Idle (Ready)'}
          subtitle="Worker pools operational"
          icon={Cpu}
          color="amber"
        />
      </div>

      {/* Recent Research Sessions */}
      <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6">
        <div className="flex items-center justify-between mb-5">
          <div>
            <h3 className="font-heading font-semibold text-lg text-white">Recent Research Sessions</h3>
            <p className="text-xs text-gray-400">Previous sessions saved in database with complete crash recovery capability</p>
          </div>
        </div>

        {sessions.length === 0 ? (
          <div className="text-center py-12 border border-dashed border-gray-800 rounded-xl">
            <Network className="w-10 h-10 text-gray-600 mx-auto mb-3" />
            <p className="text-sm text-gray-300 font-medium">No research sessions yet</p>
            <p className="text-xs text-gray-500 mt-1">Create your first research session to see multithreaded crawling in action.</p>
            <button
              onClick={onNewResearch}
              className="mt-4 px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-xs font-semibold shadow-md transition-all"
            >
              Launch First Session
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {sessions.map((session) => (
              <div
                key={session.id}
                onClick={() => onSelectSession(session)}
                className="group cursor-pointer rounded-xl bg-gray-900/60 border border-gray-800 p-4 hover:border-purple-500/50 hover:bg-gray-800/40 transition-all"
              >
                <div className="flex items-center justify-between">
                  <span className="font-heading font-semibold text-sm text-white group-hover:text-purple-300 transition-colors">
                    {session.title}
                  </span>
                  <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-purple-500/20 text-purple-300 border border-purple-500/30 capitalize">
                    {session.status}
                  </span>
                </div>
                <p className="mt-2 text-xs text-gray-400 line-clamp-2">{session.user_query}</p>
                <div className="mt-4 flex items-center justify-between text-[11px] text-gray-500 pt-3 border-t border-gray-800/60">
                  <span>{new Date(session.created_at).toLocaleDateString()}</span>
                  <span className="text-purple-400 group-hover:translate-x-1 transition-transform flex items-center gap-1 font-medium">
                    Open Studio →
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
