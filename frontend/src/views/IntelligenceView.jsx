import React, { useState, useEffect } from 'react';
import {
  Sparkles, AlertCircle, CheckCircle2, Search, ArrowRight, RefreshCw,
  Layers, ShieldCheck, Compass, Play, Network, AlertTriangle, Eye, Clock,
  HelpCircle, History, FileText
} from 'lucide-react';
import {
  fetchFullIntelligence, fetchResearchGaps, requestGapCrawl,
  queryMemory, checkWebsiteChange
} from '../services/api';

export default function IntelligenceView({ currentSession, onOpenStudio, onOpenReport }) {
  const [activeSubTab, setActiveSubTab] = useState('gaps'); // 'gaps', 'graph', 'contradictions', 'credibility', 'memory'
  const [gapsData, setGapsData] = useState(null);
  const [fullIntel, setFullIntel] = useState(null);
  const [loading, setLoading] = useState(true);
  const [requestingCrawl, setRequestingCrawl] = useState(false);
  const [feedbackMsg, setFeedbackMsg] = useState(null);

  // Research Memory follow-up input state
  const [memoryQuery, setMemoryQuery] = useState('');
  const [memoryResult, setMemoryResult] = useState(null);
  const [isQueryingMemory, setIsQueryingMemory] = useState(false);

  // Website Change Monitor state
  const [monitoringId, setMonitoringId] = useState(null);
  const [monitorResult, setMonitorResult] = useState(null);

  const loadData = async () => {
    if (!currentSession?.id) return;
    try {
      const [gapRes, fullRes] = await Promise.all([
        fetchResearchGaps(currentSession.id),
        fetchFullIntelligence(currentSession.id)
      ]);
      setGapsData(gapRes);
      setFullIntel(fullRes);
    } catch (err) {
      console.error('Error fetching intelligence:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 5000);
    return () => clearInterval(interval);
  }, [currentSession?.id]);

  const handleResolveGaps = async () => {
    if (!currentSession?.id || !gapsData?.subtopics) return;
    setRequestingCrawl(true);
    setFeedbackMsg(null);
    try {
      const gapSubtopics = gapsData.subtopics.filter(s => s.status === 'gap_detected');
      const seedUrls = gapSubtopics.flatMap(s => s.recommended_queries || []).slice(0, 3).map(
        q => `https://en.wikipedia.org/wiki/${encodeURIComponent(q.split(' ')[0])}`
      );

      if (seedUrls.length === 0) {
        seedUrls.push('https://en.wikipedia.org/wiki/Special:Random');
      }

      const res = await requestGapCrawl(currentSession.id, seedUrls);
      setFeedbackMsg(res.message);
      await loadData();
    } catch (err) {
      setFeedbackMsg(`Action error: ${err.message}`);
    } finally {
      setRequestingCrawl(false);
    }
  };

  const handleAskMemory = async (e) => {
    e.preventDefault();
    if (!memoryQuery.trim()) return;
    setIsQueryingMemory(true);
    try {
      const res = await queryMemory(memoryQuery.trim(), currentSession?.id);
      setMemoryResult(res);
    } catch (err) {
      alert(`Memory error: ${err.message}`);
    } finally {
      setIsQueryingMemory(false);
    }
  };

  const handleCheckChange = async (contentId) => {
    setMonitoringId(contentId);
    setMonitorResult(null);
    try {
      const res = await checkWebsiteChange(contentId);
      setMonitorResult(res);
    } catch (err) {
      alert(`Monitor error: ${err.message}`);
    } finally {
      setMonitoringId(null);
    }
  };

  if (!currentSession) {
    return (
      <div className="max-w-4xl mx-auto py-16 px-4 text-center">
        <Sparkles className="w-12 h-12 text-purple-400 mx-auto mb-4 animate-pulse" />
        <h2 className="font-heading font-bold text-xl text-white">No Research Session Selected</h2>
        <p className="text-xs text-gray-400 mt-2">Create or select a research session to view AI subtopic coverage and gap analysis.</p>
      </div>
    );
  }

  const overallCoverage = gapsData?.overall_coverage_percent || 0.0;
  const gapsCount = gapsData?.gaps_count || 0;
  const graphNodes = fullIntel?.graph?.nodes || [];
  const graphEdges = fullIntel?.graph?.edges || [];
  const contradictions = fullIntel?.contradictions || [];
  const credibilityList = fullIntel?.credibility || [];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
      {/* Header Banner */}
      <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full bg-purple-500/10 text-purple-300 border border-purple-500/20 text-[10px] font-semibold uppercase tracking-wider">
              Autonomous AI Research Intelligence Center
            </span>
          </div>
          <h1 className="mt-2 font-heading font-extrabold text-2xl text-white tracking-tight">
            Research Intelligence & Gap Detector
          </h1>
          <p className="text-xs text-gray-400 mt-1 max-w-2xl">
            Topic: <span className="text-gray-200 font-semibold">{currentSession.title}</span> — Evaluates coverage, source credibility, contradictions, and concept networks.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={loadData}
            className="p-2.5 rounded-xl bg-gray-800 text-gray-300 hover:text-white transition-all"
            title="Refresh Analysis"
          >
            <RefreshCw className="w-4 h-4" />
          </button>

          {gapsCount > 0 && (
            <button
              onClick={handleResolveGaps}
              disabled={requestingCrawl}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-cyan-600 hover:from-purple-500 hover:to-cyan-500 text-white text-xs font-semibold shadow-lg shadow-purple-600/20 transition-all disabled:opacity-50"
            >
              <Sparkles className="w-4 h-4" />
              {requestingCrawl ? 'Validating Budget...' : 'Auto-Resolve Gaps via Targeted Crawl'}
            </button>
          )}

          {onOpenReport && (
            <button
              onClick={onOpenReport}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold shadow-md transition-all"
            >
              <FileText className="w-4 h-4" />
              View Full Report
            </button>
          )}
        </div>
      </div>

      {feedbackMsg && (
        <div className="p-4 rounded-xl bg-purple-950/30 border border-purple-500/30 text-purple-300 text-xs flex items-center justify-between">
          <span>{feedbackMsg}</span>
          <button onClick={() => setFeedbackMsg(null)} className="text-gray-400 hover:text-white font-bold ml-4">✕</button>
        </div>
      )}

      {/* Overview Metrics Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-5 glow-violet">
          <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">Overall Coverage</span>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="font-heading font-extrabold text-3xl text-white">{overallCoverage}%</span>
            <span className="text-xs text-gray-400">target evidence</span>
          </div>
          <div className="mt-3 w-full h-1.5 rounded-full bg-gray-800 overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-purple-500 to-cyan-400 rounded-full"
              style={{ width: `${overallCoverage}%` }}
            />
          </div>
        </div>

        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-5">
          <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">Research Gaps</span>
          <div className="mt-2 flex items-baseline gap-2">
            <span className={`font-heading font-extrabold text-3xl ${gapsCount > 0 ? 'text-amber-400' : 'text-emerald-400'}`}>
              {gapsCount}
            </span>
            <span className="text-xs text-gray-400">subtopics need evidence</span>
          </div>
          <p className="mt-3 text-[10px] text-gray-500">Under 50% target threshold</p>
        </div>

        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-5">
          <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">Contradictions</span>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="font-heading font-extrabold text-3xl text-rose-400">{contradictions.length}</span>
            <span className="text-xs text-gray-400">conflicting claims</span>
          </div>
          <p className="mt-3 text-[10px] text-gray-500">Metric discrepancies between sources</p>
        </div>

        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-5">
          <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">Concept Graph</span>
          <div className="mt-2 flex items-baseline gap-2">
            <span className="font-heading font-extrabold text-3xl text-cyan-400">{graphNodes.length}</span>
            <span className="text-xs text-gray-400">entities mapped</span>
          </div>
          <p className="mt-3 text-[10px] text-gray-500">{graphEdges.length} verified connections</p>
        </div>
      </div>

      {/* Sub-Navigation Tabs */}
      <div className="flex items-center gap-2 border-b border-gray-800 pb-2 overflow-x-auto text-xs">
        <button
          onClick={() => setActiveSubTab('gaps')}
          className={`px-4 py-2 rounded-xl font-semibold transition-all flex items-center gap-2 whitespace-nowrap ${
            activeSubTab === 'gaps' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <Layers className="w-4 h-4" />
          Subtopic Coverage & Gaps
        </button>

        <button
          onClick={() => setActiveSubTab('graph')}
          className={`px-4 py-2 rounded-xl font-semibold transition-all flex items-center gap-2 whitespace-nowrap ${
            activeSubTab === 'graph' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <Network className="w-4 h-4" />
          Knowledge Graph ({graphNodes.length})
        </button>

        <button
          onClick={() => setActiveSubTab('contradictions')}
          className={`px-4 py-2 rounded-xl font-semibold transition-all flex items-center gap-2 whitespace-nowrap ${
            activeSubTab === 'contradictions' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <AlertTriangle className="w-4 h-4" />
          Contradictions ({contradictions.length})
        </button>

        <button
          onClick={() => setActiveSubTab('credibility')}
          className={`px-4 py-2 rounded-xl font-semibold transition-all flex items-center gap-2 whitespace-nowrap ${
            activeSubTab === 'credibility' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <ShieldCheck className="w-4 h-4" />
          Source Credibility ({credibilityList.length})
        </button>

        <button
          onClick={() => setActiveSubTab('memory')}
          className={`px-4 py-2 rounded-xl font-semibold transition-all flex items-center gap-2 whitespace-nowrap ${
            activeSubTab === 'memory' ? 'bg-purple-600 text-white' : 'text-gray-400 hover:text-gray-200'
          }`}
        >
          <History className="w-4 h-4" />
          Research Memory & Follow-Up
        </button>
      </div>

      {/* Tab 1: Subtopics & Gaps */}
      {activeSubTab === 'gaps' && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-4">
          <div className="flex items-center justify-between mb-2">
            <div>
              <h3 className="font-heading font-semibold text-base text-white">Subtopic Coverage & Evidence Breakdown</h3>
              <p className="text-xs text-gray-400">Coverage is calculated as (Verified Supporting Documents / Target Sources) × 100</p>
            </div>
          </div>

          {(!gapsData?.subtopics || gapsData.subtopics.length === 0) ? (
            <p className="text-center text-xs text-gray-500 py-10">No subtopics evaluated yet. Start a research session to begin tracking.</p>
          ) : (
            <div className="space-y-3.5">
              {gapsData.subtopics.map((sub) => {
                const isGap = sub.status === 'gap_detected';
                const isSatisfied = sub.status === 'satisfied';

                return (
                  <div
                    key={sub.subtopic_id}
                    className={`rounded-xl border p-4 transition-all ${
                      isGap
                        ? 'bg-rose-950/10 border-rose-500/30'
                        : isSatisfied
                        ? 'bg-emerald-950/10 border-emerald-500/30'
                        : 'bg-gray-900/60 border-gray-800'
                    }`}
                  >
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                      <div className="flex-1">
                        <div className="flex items-center gap-2">
                          <span
                            className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border ${
                              isGap
                                ? 'bg-rose-500/20 text-rose-300 border-rose-500/30'
                                : isSatisfied
                                ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
                                : 'bg-amber-500/20 text-amber-300 border-amber-500/30'
                            }`}
                          >
                            {isGap ? 'Gap Detected' : isSatisfied ? 'Satisfied' : 'Researching'}
                          </span>
                          <h4 className="font-heading font-bold text-sm text-white">{sub.title}</h4>
                        </div>
                        <p className="text-xs text-gray-400 mt-1">{sub.gap_reason}</p>
                      </div>

                      <div className="sm:text-right min-w-[140px]">
                        <div className="flex sm:justify-end items-baseline gap-1.5">
                          <span className="font-heading font-bold text-base text-white">{sub.coverage_percent}%</span>
                          <span className="text-[10px] text-gray-500 font-mono">({sub.evidence_count} sources)</span>
                        </div>
                        <div className="w-full sm:w-32 h-1.5 rounded-full bg-gray-800 mt-1.5 overflow-hidden">
                          <div
                            className={`h-full rounded-full transition-all duration-300 ${
                              isGap ? 'bg-rose-400' : isSatisfied ? 'bg-emerald-400' : 'bg-amber-400'
                            }`}
                            style={{ width: `${sub.coverage_percent}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Tab 2: Interactive Knowledge Graph */}
      {activeSubTab === 'graph' && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-4">
          <div>
            <h3 className="font-heading font-semibold text-base text-white flex items-center gap-2">
              <Network className="w-4 h-4 text-cyan-400" />
              Interactive Concept Network & Entity Graph
            </h3>
            <p className="text-xs text-gray-400 mt-0.5">
              Extracted concepts connected by evidence-supported semantic relationships:
            </p>
          </div>

          {graphNodes.length === 0 ? (
            <p className="text-center text-xs text-gray-500 py-10">No concept entities extracted yet. Crawl more pages to populate the graph.</p>
          ) : (
            <div className="space-y-4">
              {/* Entity Pills */}
              <div className="flex flex-wrap gap-2 p-4 rounded-xl bg-gray-900/60 border border-gray-800">
                {graphNodes.map((n) => (
                  <span
                    key={n.id}
                    className="px-2.5 py-1 rounded-lg text-xs font-medium bg-purple-950/40 text-purple-300 border border-purple-500/30 flex items-center gap-1.5"
                  >
                    <span className="w-1.5 h-1.5 rounded-full bg-cyan-400" />
                    {n.label}
                  </span>
                ))}
              </div>

              {/* Edge Relationships List */}
              <div className="space-y-2">
                <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider">Evidence-Backed Relationships</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {graphEdges.map((e) => {
                    const src = graphNodes.find(n => n.id === e.from)?.label || 'Entity';
                    const tgt = graphNodes.find(n => n.id === e.to)?.label || 'Entity';
                    return (
                      <div key={e.id} className="p-3 rounded-xl bg-gray-900/60 border border-gray-800 space-y-1.5">
                        <div className="flex items-center gap-2 text-xs">
                          <span className="font-bold text-white">{src}</span>
                          <span className="px-1.5 py-0.5 rounded bg-purple-500/20 text-purple-300 font-mono text-[10px]">
                            {e.label}
                          </span>
                          <span className="font-bold text-white">{tgt}</span>
                        </div>
                        <p className="text-[11px] text-gray-400 italic">"{e.evidence}"</p>
                        <a href={e.source_url} target="_blank" rel="noopener noreferrer" className="text-[10px] text-cyan-400 hover:underline block truncate">
                          Source: {e.source_url}
                        </a>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tab 3: Contradictions */}
      {activeSubTab === 'contradictions' && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-4">
          <div>
            <h3 className="font-heading font-semibold text-base text-white flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-rose-400" />
              Cross-Source Contradiction Detection
            </h3>
            <p className="text-xs text-gray-400 mt-0.5">
              Identifies conflicting numeric claims and divergent timelines across different publishers:
            </p>
          </div>

          {contradictions.length === 0 ? (
            <div className="text-center py-10 text-gray-500 text-xs">
              <CheckCircle2 className="w-8 h-8 text-emerald-500 mx-auto mb-2" />
              No conflicting claims detected across currently crawled pages.
            </div>
          ) : (
            <div className="space-y-4">
              {contradictions.map((c, i) => (
                <div key={i} className="rounded-xl bg-gray-900/60 border border-rose-500/30 p-4 space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-rose-300 uppercase tracking-wider">
                      Conflict Area: {c.topic}
                    </span>
                    <span className="text-[10px] px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/30">
                      Unresolved Discrepancy
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <div className="p-3 rounded-lg bg-black/30 border border-gray-800 space-y-1">
                      <span className="text-[10px] text-purple-400 font-semibold">Source A: {c.source_a.title || 'Source'}</span>
                      <p className="text-xs text-gray-200">"{c.source_a.claim}"</p>
                      <a href={c.source_a.url} target="_blank" rel="noopener noreferrer" className="text-[10px] text-purple-400 hover:underline block truncate">
                        {c.source_a.url}
                      </a>
                    </div>

                    <div className="p-3 rounded-lg bg-black/30 border border-gray-800 space-y-1">
                      <span className="text-[10px] text-cyan-400 font-semibold">Source B: {c.source_b.title || 'Source'}</span>
                      <p className="text-xs text-gray-200">"{c.source_b.claim}"</p>
                      <a href={c.source_b.url} target="_blank" rel="noopener noreferrer" className="text-[10px] text-cyan-400 hover:underline block truncate">
                        {c.source_b.url}
                      </a>
                    </div>
                  </div>

                  <div className="p-2.5 rounded-lg bg-purple-950/20 border border-purple-500/20 text-xs text-purple-200">
                    <strong>Contextual Difference Analysis:</strong> {c.context_difference}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tab 4: Source Credibility */}
      {activeSubTab === 'credibility' && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-4">
          <div>
            <h3 className="font-heading font-semibold text-base text-white flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-emerald-400" />
              Source Credibility & Reputation Assessment
            </h3>
            <p className="text-xs text-gray-400 mt-0.5">
              Transparent indicators (domain authority, citations, opinion markers, content depth). No scores are treated as absolute truth.
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-gray-800 text-gray-400 uppercase tracking-wider text-[10px]">
                  <th className="pb-3 pl-3">Source Title & URL</th>
                  <th className="pb-3 px-3">Confidence Tier</th>
                  <th className="pb-3 px-3">Score</th>
                  <th className="pb-3 px-3">Indicators & Reasoning</th>
                  <th className="pb-3 pr-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-800/60 font-sans">
                {credibilityList.map((s) => {
                  const isHigh = s.credibility_tier === 'higher';
                  const isLow = s.credibility_tier === 'lower';

                  return (
                    <tr key={s.content_id} className="hover:bg-gray-800/30 transition-colors">
                      <td className="py-3 pl-3 max-w-xs">
                        <div className="font-semibold text-white truncate">{s.title || 'Web Document'}</div>
                        <a href={s.url} target="_blank" rel="noopener noreferrer" className="text-[10px] text-purple-400 hover:underline truncate block">
                          {s.url}
                        </a>
                      </td>
                      <td className="py-3 px-3">
                        <span
                          className={`text-[10px] font-bold px-2 py-0.5 rounded-full border uppercase ${
                            isHigh
                              ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30'
                              : isLow
                              ? 'bg-rose-500/20 text-rose-300 border-rose-500/30'
                              : 'bg-amber-500/20 text-amber-300 border-amber-500/30'
                          }`}
                        >
                          {s.credibility_tier}
                        </span>
                      </td>
                      <td className="py-3 px-3 font-mono font-semibold text-white">{s.score}</td>
                      <td className="py-3 px-3 text-gray-300 max-w-sm text-[11px]">{s.reasoning}</td>
                      <td className="py-3 pr-3 text-right">
                        <button
                          onClick={() => handleCheckChange(s.content_id)}
                          disabled={monitoringId === s.content_id}
                          className="px-2.5 py-1 rounded-lg bg-gray-800 hover:bg-gray-700 text-gray-300 text-[10px] font-medium transition-colors"
                          title="Check if page has changed on the live web"
                        >
                          {monitoringId === s.content_id ? 'Checking...' : 'Check Diff'}
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {monitorResult && (
            <div className="mt-4 p-4 rounded-xl bg-cyan-950/20 border border-cyan-500/30 text-xs text-cyan-200 space-y-1">
              <strong>Website Change Intelligence Result:</strong>
              <p>{monitorResult.has_changed ? monitorResult.summary : monitorResult.message}</p>
            </div>
          )}
        </div>
      )}

      {/* Tab 5: Research Memory */}
      {activeSubTab === 'memory' && (
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-5">
          <div>
            <h3 className="font-heading font-semibold text-base text-white flex items-center gap-2">
              <History className="w-4 h-4 text-purple-400" />
              Research Memory & Follow-Up Engine
            </h3>
            <p className="text-xs text-gray-400 mt-0.5">
              Ask follow-up questions to query stored knowledge from previous sessions without re-crawling duplicate pages:
            </p>
          </div>

          <form onSubmit={handleAskMemory} className="flex gap-2">
            <input
              type="text"
              value={memoryQuery}
              onChange={(e) => setMemoryQuery(e.target.value)}
              placeholder="e.g., What are the environmental advantages of solid-state vs conventional lithium?"
              className="flex-1 px-4 py-2.5 rounded-xl bg-gray-900 border border-gray-800 focus:border-purple-500 text-xs text-white placeholder-gray-500"
            />
            <button
              type="submit"
              disabled={isQueryingMemory}
              className="px-5 py-2.5 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-xs font-bold transition-all disabled:opacity-50"
            >
              {isQueryingMemory ? 'Querying...' : 'Query Memory'}
            </button>
          </form>

          {memoryResult && (
            <div className="space-y-4 pt-2">
              <div className="p-3.5 rounded-xl bg-purple-950/20 border border-purple-500/30 text-xs text-purple-200">
                <strong>Memory Recommendation:</strong> {memoryResult.recommendation}
              </div>

              <div className="space-y-2.5">
                <h4 className="text-xs font-semibold text-gray-300 uppercase tracking-wider">Relevant Cached Evidence Passages</h4>
                {memoryResult.cached_passages.map((cp, idx) => (
                  <div key={idx} className="p-3.5 rounded-xl bg-gray-900/60 border border-gray-800 space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-bold text-white">{cp.title}</span>
                      <span className="font-mono text-purple-300 text-[10px]">Relevance: {cp.relevance_score * 100}%</span>
                    </div>
                    <p className="text-xs text-gray-300 leading-relaxed font-sans">{cp.passage}</p>
                    <a href={cp.url} target="_blank" rel="noopener noreferrer" className="text-[10px] text-cyan-400 hover:underline block truncate">
                      Source: {cp.url}
                    </a>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
