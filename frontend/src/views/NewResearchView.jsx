import React, { useState } from 'react';
import { Compass, Sparkles, Globe, Cpu, Layers, Sliders, Play, CheckCircle2, AlertTriangle, Plus, Trash2, Edit3, ArrowRight } from 'lucide-react';
import { createSession, startCrawl, generateResearchPlan, updateResearchPlan } from '../services/api';

export default function NewResearchView({ onCrawlStarted }) {
  const [title, setTitle] = useState('Solid-State Battery Technology');
  const [query, setQuery] = useState('Commercial production viability, energy density limits, and safety metrics of solid-state EV batteries compared with lithium-ion.');
  const [seedUrls, setSeedUrls] = useState([
    'https://en.wikipedia.org/wiki/Solid-state_battery',
    'https://news.mit.edu/topic/batteries',
    'https://www.nature.com/subjects/batteries'
  ].join('\n'));

  const [workerCount, setWorkerCount] = useState(4);
  const [maxPages, setMaxPages] = useState(15);
  const [maxDepth, setMaxDepth] = useState(1);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isPlanning, setIsPlanning] = useState(false);
  const [error, setError] = useState(null);

  // AI Generated Subtopics for user review/editing
  const [planSessionId, setPlanSessionId] = useState(null);
  const [subtopics, setSubtopics] = useState([]);
  const [newSubtopicTitle, setNewSubtopicTitle] = useState('');

  const handleGeneratePlan = async () => {
    setError(null);
    setIsPlanning(true);
    try {
      // Create session first if not yet created
      let sessId = planSessionId;
      if (!sessId) {
        const parsedUrls = seedUrls.split('\n').map(u => u.trim()).filter(u => u.length > 0);
        const session = await createSession({
          title,
          user_query: query,
          max_pages: maxPages,
          max_depth: maxDepth,
          max_workers: workerCount,
          starting_urls: parsedUrls
        });
        sessId = session.id;
        setPlanSessionId(sessId);
      }

      const planData = await generateResearchPlan(sessId, { title, user_query: query });
      setSubtopics(planData.subtopics || []);
    } catch (err) {
      setError(err.message || 'Failed to generate plan');
    } finally {
      setIsPlanning(false);
    }
  };

  const handleAddSubtopic = () => {
    if (!newSubtopicTitle.trim()) return;
    setSubtopics([
      ...subtopics,
      {
        title: newSubtopicTitle.trim(),
        description: 'Custom research subtopic defined by user',
        target_coverage: 1.0,
        current_coverage: 0.0,
        status: 'pending'
      }
    ]);
    setNewSubtopicTitle('');
  };

  const handleDeleteSubtopic = (index) => {
    setSubtopics(subtopics.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      const parsedUrls = seedUrls
        .split('\n')
        .map((u) => u.trim())
        .filter((u) => u.length > 0);

      if (parsedUrls.length === 0) {
        throw new Error('Please enter at least one starting URL.');
      }

      let sessionId = planSessionId;
      let sessionObj = null;

      if (!sessionId) {
        sessionObj = await createSession({
          title,
          user_query: query,
          max_pages: maxPages,
          max_depth: maxDepth,
          max_workers: workerCount,
          starting_urls: parsedUrls
        });
        sessionId = sessionObj.id;
      }

      // If user reviewed or modified subtopics, save them
      if (subtopics.length > 0) {
        await updateResearchPlan(sessionId, { subtopics });
      }

      // Start Multithreaded Crawl Engine
      const job = await startCrawl(sessionId, {
        worker_count: workerCount,
        max_pages: maxPages,
        max_depth: maxDepth,
        seed_urls: parsedUrls
      });

      // Notify parent to switch view to Live Studio
      onCrawlStarted(sessionObj || { id: sessionId, title, user_query: query }, job);
    } catch (err) {
      setError(err.message || 'Failed to start research session');
    } finally {
      setIsSubmitting(false);
    }
  };

  const loadExampleSeeds = () => {
    setTitle('Quantum Computing Breakthroughs');
    setQuery('Current qubit coherence time records, quantum error correction protocols, and practical quantum supremacy milestones.');
    setSeedUrls([
      'https://en.wikipedia.org/wiki/Quantum_computing',
      'https://phys.org/physics-news/quantum-physics/',
      'https://www.technologyreview.com/topic/quantum-computing/'
    ].join('\n'));
    setSubtopics([]);
    setPlanSessionId(null);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="font-heading font-extrabold text-2xl text-white">Create New Research Workspace</h1>
          <p className="text-xs text-gray-400 mt-1">Configure research goals, review AI subtopics, and set OS worker thread parameters</p>
        </div>
        <button
          type="button"
          onClick={loadExampleSeeds}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-purple-500/10 text-purple-300 border border-purple-500/30 text-xs font-medium hover:bg-purple-500/20 transition-all"
        >
          <Sparkles className="w-3.5 h-3.5" />
          Load Example Scenario
        </button>
      </div>

      {error && (
        <div className="mb-6 p-4 rounded-xl bg-rose-950/30 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-3">
          <AlertTriangle className="w-5 h-5 flex-shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Research Objective Card */}
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="font-heading font-semibold text-sm text-gray-200 uppercase tracking-wider flex items-center gap-2">
              <Compass className="w-4 h-4 text-purple-400" />
              1. Research Topic & Objectives
            </h2>
            <button
              type="button"
              onClick={handleGeneratePlan}
              disabled={isPlanning}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gradient-to-r from-purple-600 to-cyan-600 hover:from-purple-500 hover:to-cyan-500 text-white text-xs font-semibold shadow-md transition-all disabled:opacity-50"
            >
              <Sparkles className="w-3.5 h-3.5" />
              {isPlanning ? 'Analyzing Topic...' : 'Draft AI Research Plan'}
            </button>
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-300 mb-1.5">Research Title</label>
            <input
              type="text"
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g., Solid-State Battery Commercialization"
              className="w-full px-4 py-2.5 rounded-xl bg-gray-900 border border-gray-800 focus:border-purple-500 focus:ring-1 focus:ring-purple-500 text-sm text-white placeholder-gray-500 transition-all"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-300 mb-1.5">Detailed Research Objective / Question</label>
            <textarea
              rows={3}
              required
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Explain the specific goals, key questions, or hypothesis..."
              className="w-full px-4 py-2.5 rounded-xl bg-gray-900 border border-gray-800 focus:border-purple-500 focus:ring-1 focus:ring-purple-500 text-sm text-white placeholder-gray-500 transition-all resize-none"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-gray-300 mb-1.5 flex items-center justify-between">
              <span>Starting Seed URLs (One per line)</span>
              <span className="text-[10px] text-gray-500">SSRF validation automatically enforced</span>
            </label>
            <textarea
              rows={3}
              required
              value={seedUrls}
              onChange={(e) => setSeedUrls(e.target.value)}
              placeholder="https://example.com/topic"
              className="w-full px-4 py-2.5 rounded-xl bg-gray-900 border border-gray-800 focus:border-purple-500 focus:ring-1 focus:ring-purple-500 text-xs font-mono text-cyan-300 placeholder-gray-600 transition-all resize-none"
            />
          </div>
        </div>

        {/* AI Research Plan Review & Editor (Module 1 Requirement) */}
        {subtopics.length > 0 && (
          <div className="rounded-2xl bg-[#111827] border border-purple-500/30 p-6 space-y-4 glow-violet">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-heading font-semibold text-sm text-white flex items-center gap-2">
                  <Layers className="w-4 h-4 text-purple-400" />
                  Review & Edit AI Research Plan
                </h3>
                <p className="text-xs text-gray-400 mt-0.5">
                  The AI Agent decomposed your topic into {subtopics.length} targeted subtopics. Customize before launching:
                </p>
              </div>
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 font-semibold">
                Human-in-the-Loop Approved
              </span>
            </div>

            <div className="space-y-2.5">
              {subtopics.map((sub, idx) => (
                <div key={idx} className="flex items-start justify-between gap-3 p-3 rounded-xl bg-gray-900/80 border border-gray-800">
                  <div className="flex-1">
                    <h4 className="text-xs font-semibold text-white">{sub.title}</h4>
                    {sub.description && <p className="text-[11px] text-gray-400 mt-0.5">{sub.description}</p>}
                  </div>
                  <button
                    type="button"
                    onClick={() => handleDeleteSubtopic(idx)}
                    className="p-1.5 text-gray-500 hover:text-rose-400 rounded-lg hover:bg-gray-800 transition-colors"
                    title="Remove subtopic"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}
            </div>

            {/* Add Custom Subtopic */}
            <div className="flex gap-2 pt-2 border-t border-gray-800">
              <input
                type="text"
                value={newSubtopicTitle}
                onChange={(e) => setNewSubtopicTitle(e.target.value)}
                placeholder="Add another custom research subtopic..."
                className="flex-1 px-3 py-1.5 rounded-xl bg-gray-900 border border-gray-800 text-xs text-white placeholder-gray-500 focus:border-purple-500"
              />
              <button
                type="button"
                onClick={handleAddSubtopic}
                className="flex items-center gap-1 px-3 py-1.5 rounded-xl bg-gray-800 hover:bg-gray-700 text-gray-200 text-xs font-medium transition-colors"
              >
                <Plus className="w-3.5 h-3.5" />
                Add
              </button>
            </div>
          </div>
        )}

        {/* OS Concurrency & Budget Card */}
        <div className="rounded-2xl bg-[#111827] border border-gray-800 p-6 space-y-5">
          <h2 className="font-heading font-semibold text-sm text-gray-200 uppercase tracking-wider flex items-center gap-2">
            <Cpu className="w-4 h-4 text-cyan-400" />
            2. Operating Systems & Multithreading Controls
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
            {/* Worker threads */}
            <div className="bg-gray-900/60 p-4 rounded-xl border border-gray-800/80">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-gray-300 font-medium">Worker Threads</span>
                <span className="text-xs font-bold text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/20">
                  {workerCount} Threads
                </span>
              </div>
              <input
                type="range"
                min="1"
                max="16"
                value={workerCount}
                onChange={(e) => setWorkerCount(parseInt(e.target.value))}
                className="w-full accent-cyan-400 cursor-pointer"
              />
              <p className="mt-2 text-[10px] text-gray-500">ThreadPoolExecutor concurrency pool size</p>
            </div>

            {/* Max Pages Budget */}
            <div className="bg-gray-900/60 p-4 rounded-xl border border-gray-800/80">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-gray-300 font-medium">Max Pages Budget</span>
                <span className="text-xs font-bold text-purple-400 bg-purple-500/10 px-2 py-0.5 rounded border border-purple-500/20">
                  {maxPages} Pages
                </span>
              </div>
              <input
                type="range"
                min="5"
                max="50"
                step="5"
                value={maxPages}
                onChange={(e) => setMaxPages(parseInt(e.target.value))}
                className="w-full accent-purple-400 cursor-pointer"
              />
              <p className="mt-2 text-[10px] text-gray-500">Hard stop limit to prevent runaway loops</p>
            </div>

            {/* Crawl Depth */}
            <div className="bg-gray-900/60 p-4 rounded-xl border border-gray-800/80">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-gray-300 font-medium">Crawl Depth</span>
                <span className="text-xs font-bold text-indigo-400 bg-indigo-500/10 px-2 py-0.5 rounded border border-indigo-500/20">
                  Depth {maxDepth}
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="3"
                value={maxDepth}
                onChange={(e) => setMaxDepth(parseInt(e.target.value))}
                className="w-full accent-indigo-400 cursor-pointer"
              />
              <p className="mt-2 text-[10px] text-gray-500">0 = Seed only, 1 = Children, 2 = Grandchildren</p>
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <div className="flex justify-end gap-4">
          <button
            type="submit"
            disabled={isSubmitting}
            className="flex items-center gap-2 px-6 py-3 rounded-xl bg-gradient-to-r from-purple-600 via-indigo-600 to-cyan-600 hover:from-purple-500 hover:to-cyan-500 text-white text-xs font-bold uppercase tracking-wider shadow-lg shadow-purple-600/30 transition-all hover:scale-[1.02] active:scale-[0.98] disabled:opacity-50"
          >
            {isSubmitting ? (
              <>
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Spawning Worker Pool...
              </>
            ) : (
              <>
                <Play className="w-4 h-4" />
                {subtopics.length > 0 ? 'Approve Plan & Launch Crawler' : 'Start Multithreaded Crawl Engine'}
              </>
            )}
          </button>
        </div>
      </form>
    </div>
  );
}
