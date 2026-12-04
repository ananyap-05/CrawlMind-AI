import React from 'react';
import { Cpu, Globe, CheckCircle2, AlertCircle, Clock } from 'lucide-react';

export default function WorkerStudio({ workers, workerCount }) {
  // Generate list of workers up to workerCount
  const workerList = Array.from({ length: workerCount }, (_, i) => {
    const id = `Worker-${String(i + 1).padStart(2, '0')}`;
    return workers[id] || { id, status: 'idle', url: null, response_time_ms: null };
  });

  return (
    <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6">
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-purple-500/10 text-purple-400 border border-purple-500/20">
            <Cpu className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-heading font-semibold text-base text-white">Active Worker Thread Pool</h3>
            <p className="text-xs text-gray-400">Concurrent OS worker threads executing inside ThreadPoolExecutor</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-xs px-2.5 py-1 rounded-full bg-purple-500/20 text-purple-300 border border-purple-500/30 font-medium">
            {workerCount} Concurrent Threads
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3.5">
        {workerList.map((worker) => {
          const isBusy = worker.status === 'busy' || worker.status === 'crawling';
          return (
            <div
              key={worker.id}
              className={`relative overflow-hidden rounded-xl border p-4 transition-all duration-300 ${
                isBusy
                  ? 'bg-gradient-to-br from-purple-950/40 via-gray-900 to-cyan-950/40 border-purple-500/50 glow-violet'
                  : 'bg-gray-900/60 border-gray-800/80 hover:border-gray-700'
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-heading font-bold text-xs text-gray-200 tracking-wider flex items-center gap-1.5">
                  <Cpu className={`w-3.5 h-3.5 ${isBusy ? 'text-cyan-400 animate-spin' : 'text-gray-500'}`} />
                  {worker.id}
                </span>
                <span
                  className={`inline-flex items-center gap-1 text-[10px] font-semibold px-2 py-0.5 rounded-full ${
                    isBusy
                      ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 animate-pulse'
                      : 'bg-gray-800 text-gray-400 border border-gray-700'
                  }`}
                >
                  <span className={`w-1.5 h-1.5 rounded-full ${isBusy ? 'bg-cyan-400' : 'bg-gray-500'}`} />
                  {isBusy ? 'Crawling' : 'Idle'}
                </span>
              </div>

              <div className="mt-3">
                <p className="text-[11px] text-gray-400 truncate flex items-center gap-1.5">
                  <Globe className="w-3 h-3 text-gray-500 flex-shrink-0" />
                  <span className="truncate">{worker.url || 'Awaiting URL from queue...'}</span>
                </p>
                {worker.response_time_ms && (
                  <p className="mt-1 text-[10px] text-purple-300/80 flex items-center gap-1">
                    <Clock className="w-2.5 h-2.5" />
                    Last latency: {worker.response_time_ms} ms
                  </p>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
