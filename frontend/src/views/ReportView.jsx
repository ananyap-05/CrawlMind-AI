import React, { useState, useEffect } from 'react';
import { FileText, Download, RefreshCw, CheckCircle2, ShieldCheck, AlertCircle, ArrowLeft, Printer } from 'lucide-react';
import { generateReport, fetchReport } from '../services/api';

export default function ReportView({ currentSession, onBackToStudio }) {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState(null);

  const loadReport = async () => {
    if (!currentSession?.id) return;
    try {
      setError(null);
      const data = await fetchReport(currentSession.id);
      setReport(data);
    } catch (err) {
      // Not yet generated, prompt generation
      setReport(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReport();
  }, [currentSession?.id]);

  const handleGenerate = async () => {
    if (!currentSession?.id) return;
    setGenerating(true);
    setError(null);
    try {
      const data = await generateReport(currentSession.id);
      setReport(data);
    } catch (err) {
      setError(err.message || 'Failed to generate report');
    } finally {
      setGenerating(false);
    }
  };

  const handlePrintPdf = () => {
    if (!currentSession?.id) return;
    window.open(`/api/v1/sessions/${currentSession.id}/report/html?print=true`, '_blank');
  };

  if (!currentSession) {
    return (
      <div className="max-w-4xl mx-auto py-16 px-4 text-center">
        <FileText className="w-12 h-12 text-purple-400 mx-auto mb-4 animate-pulse" />
        <h2 className="font-heading font-bold text-xl text-white">No Research Session Selected</h2>
        <p className="text-xs text-gray-400 mt-2">Create or select a research session to generate a verified evidence report.</p>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      {/* Header bar */}
      <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-[10px] font-semibold uppercase tracking-wider">
              Evidence-Based Intelligence
            </span>
          </div>
          <h1 className="mt-2 font-heading font-extrabold text-2xl text-white tracking-tight">
            Research Report: {currentSession.title}
          </h1>
          <p className="text-xs text-gray-400 mt-1">
            Generated with verified citations, cross-source contradictions, credibility ratings, and research gaps.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {report && (
            <button
              onClick={handlePrintPdf}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-xs font-semibold shadow-lg shadow-purple-600/20 transition-all"
            >
              <Printer className="w-4 h-4" />
              Export / Print PDF
            </button>
          )}

          <button
            onClick={handleGenerate}
            disabled={generating}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white text-xs font-semibold transition-all disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${generating ? 'animate-spin' : ''}`} />
            {generating ? 'Compiling Evidence...' : report ? 'Regenerate Report' : 'Generate Full Report'}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-950/30 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-rose-400 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {!report && !generating && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-12 text-center">
          <FileText className="w-12 h-12 text-gray-600 mx-auto mb-3" />
          <h3 className="font-heading font-semibold text-lg text-white">No Report Generated Yet</h3>
          <p className="text-xs text-gray-400 max-w-md mx-auto mt-2">
            Click "Generate Full Report" above to synthesize all crawled pages, subtopic coverage, source assessments, and contradictions into an executive report.
          </p>
          <button
            onClick={handleGenerate}
            className="mt-5 px-5 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-xs font-bold transition-all"
          >
            Generate Verified Report Now
          </button>
        </div>
      )}

      {report && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-8 space-y-6">
          <div className="flex items-center justify-between pb-4 border-b border-gray-800 text-xs text-gray-400">
            <span>Generated: {new Date(report.generated_at).toLocaleString()}</span>
            <span className="font-semibold text-emerald-400 flex items-center gap-1.5">
              <ShieldCheck className="w-4 h-4" /> 100% Traceable Citations
            </span>
          </div>

          <div className="prose prose-invert max-w-none text-xs sm:text-sm text-gray-200 leading-relaxed font-sans whitespace-pre-wrap">
            {report.full_markdown}
          </div>
        </div>
      )}
    </div>
  );
}
