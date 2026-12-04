import React, { useState } from 'react';
import { ExternalLink, CheckCircle, XCircle, Loader2, Clock, Filter } from 'lucide-react';

export default function LiveUrlTable({ urls = [] }) {
  const [filter, setFilter] = useState('all');

  const filteredUrls = urls.filter((item) => {
    if (filter === 'all') return true;
    return item.status === filter;
  });

  const statusBadges = {
    completed: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
    crawling: 'bg-cyan-500/10 text-cyan-400 border-cyan-500/20 animate-pulse',
    pending: 'bg-purple-500/10 text-purple-400 border-purple-500/20',
    failed: 'bg-rose-500/10 text-rose-400 border-rose-500/20',
  };

  return (
    <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-5">
        <div>
          <h3 className="font-heading font-semibold text-base text-white">Live Discovered & Processed URLs</h3>
          <p className="text-xs text-gray-400">Real-time persistent queue with atomic lock tracking</p>
        </div>

        {/* Filter pills */}
        <div className="flex items-center gap-1.5 bg-gray-900/80 p-1 rounded-xl border border-gray-800 text-xs">
          {['all', 'completed', 'crawling', 'pending', 'failed'].map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1 rounded-lg capitalize font-medium transition-all ${
                filter === f
                  ? 'bg-purple-600 text-white shadow-sm'
                  : 'text-gray-400 hover:text-gray-200'
              }`}
            >
              {f} ({urls.filter((u) => f === 'all' || u.status === f).length})
            </button>
          ))}
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-gray-800 text-gray-400 uppercase tracking-wider text-[10px]">
              <th className="pb-3 pl-3">URL</th>
              <th className="pb-3 px-3">Status</th>
              <th className="pb-3 px-3">Depth</th>
              <th className="pb-3 px-3">Priority</th>
              <th className="pb-3 px-3">Worker</th>
              <th className="pb-3 pr-3 text-right">Discovered</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800/60 font-mono text-[11px]">
            {filteredUrls.length === 0 ? (
              <tr>
                <td colSpan={6} className="py-8 text-center text-gray-500 font-sans text-xs">
                  No URLs in this category yet.
                </td>
              </tr>
            ) : (
              filteredUrls.map((item) => (
                <tr key={item.id} className="hover:bg-gray-800/30 transition-colors">
                  <td className="py-3 pl-3 max-w-md truncate text-gray-200 font-sans">
                    <a
                      href={item.raw_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="hover:text-cyan-400 flex items-center gap-1.5 transition-colors group"
                    >
                      <span className="truncate">{item.raw_url}</span>
                      <ExternalLink className="w-3 h-3 text-gray-500 group-hover:text-cyan-400 flex-shrink-0" />
                    </a>
                  </td>
                  <td className="py-3 px-3">
                    <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-[10px] font-semibold capitalize ${statusBadges[item.status] || ''}`}>
                      {item.status === 'crawling' && <Loader2 className="w-2.5 h-2.5 animate-spin" />}
                      {item.status === 'completed' && <CheckCircle className="w-2.5 h-2.5" />}
                      {item.status === 'failed' && <XCircle className="w-2.5 h-2.5" />}
                      {item.status}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-gray-400">{item.depth}</td>
                  <td className="py-3 px-3">
                    <span className="text-purple-300 font-semibold">{item.priority}</span>
                  </td>
                  <td className="py-3 px-3 text-gray-400">
                    {item.worker_id ? (
                      <span className="px-1.5 py-0.5 rounded bg-gray-800 text-cyan-300 text-[10px]">
                        {item.worker_id}
                      </span>
                    ) : (
                      '—'
                    )}
                  </td>
                  <td className="py-3 pr-3 text-right text-gray-500 font-sans text-[10px]">
                    {item.discovered_at ? new Date(item.discovered_at).toLocaleTimeString() : '—'}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
