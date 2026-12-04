import React from 'react';

export default function MetricCard({ title, value, subtitle, icon: Icon, color = 'violet' }) {
  const colorStyles = {
    violet: 'from-purple-500/10 to-transparent border-purple-500/20 text-purple-400',
    cyan: 'from-cyan-500/10 to-transparent border-cyan-500/20 text-cyan-400',
    emerald: 'from-emerald-500/10 to-transparent border-emerald-500/20 text-emerald-400',
    amber: 'from-amber-500/10 to-transparent border-amber-500/20 text-amber-400',
  };

  return (
    <div className={`relative overflow-hidden rounded-2xl bg-gradient-to-b ${colorStyles[color]} border p-5 bg-[#111827]/80 backdrop-blur-sm hover:border-gray-700 transition-all group`}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">{title}</span>
        {Icon && (
          <div className="p-2 rounded-xl bg-gray-800/80 text-gray-300 group-hover:scale-110 transition-transform">
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
      <div className="mt-3 flex items-baseline gap-2">
        <span className="font-heading font-bold text-3xl text-white tracking-tight">{value}</span>
      </div>
      {subtitle && <p className="mt-1 text-xs text-gray-400">{subtitle}</p>}
    </div>
  );
}
