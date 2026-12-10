/**
 * CrawlMind AI - API Client
 */

const API_BASE = 'https://crawlmind-ai-backend.onrender.com/api/v1';

export async function fetchStats() {
  const res = await fetch(`${API_BASE}/stats`);
  if (!res.ok) throw new Error('Failed to load system stats');
  return res.json();
}

export async function fetchSessions() {
  const res = await fetch(`${API_BASE}/sessions`);
  if (!res.ok) throw new Error('Failed to load sessions');
  return res.json();
}

export async function createSession(payload) {
  const res = await fetch(`${API_BASE}/sessions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error('Failed to create research session');
  return res.json();
}

export async function startCrawl(sessionId, payload) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/crawl/start`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error('Failed to start crawl job');
  return res.json();
}

export async function pauseCrawl(jobId) {
  const res = await fetch(`${API_BASE}/jobs/${jobId}/pause`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to pause crawl job');
  return res.json();
}

export async function resumeCrawl(jobId) {
  const res = await fetch(`${API_BASE}/jobs/${jobId}/resume`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to resume crawl job');
  return res.json();
}

export async function stopCrawl(jobId) {
  const res = await fetch(`${API_BASE}/jobs/${jobId}/stop`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to stop crawl job');
  return res.json();
}

export async function fetchJob(jobId) {
  const res = await fetch(`${API_BASE}/jobs/${jobId}`);
  if (!res.ok) throw new Error('Failed to fetch job details');
  return res.json();
}

export async function fetchJobUrls(jobId) {
  const res = await fetch(`${API_BASE}/jobs/${jobId}/urls?limit=100`);
  if (!res.ok) throw new Error('Failed to fetch job URLs');
  return res.json();
}

export async function fetchJobContent(jobId) {
  const res = await fetch(`${API_BASE}/jobs/${jobId}/content?limit=50`);
  if (!res.ok) throw new Error('Failed to fetch job content');
  return res.json();
}

export async function generateResearchPlan(sessionId, payload) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/agent/plan`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error('Failed to generate AI research plan');
  return res.json();
}

export async function getResearchPlan(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/agent/plan`);
  if (!res.ok) throw new Error('Failed to fetch research plan');
  return res.json();
}

export async function updateResearchPlan(sessionId, payload) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/agent/plan`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error('Failed to update research plan');
  return res.json();
}

export async function fetchResearchGaps(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/agent/gaps`);
  if (!res.ok) throw new Error('Failed to analyze research gaps');
  return res.json();
}

export async function requestGapCrawl(sessionId, requestedUrls) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/agent/request-gap-crawl`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(requestedUrls)
  });
  if (!res.ok) throw new Error('Failed to request follow-up crawl');
  return res.json();
}

export async function fetchFullIntelligence(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/intelligence/full-analysis`);
  if (!res.ok) throw new Error('Failed to load full intelligence analysis');
  return res.json();
}

export async function fetchKnowledgeGraph(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/intelligence/graph`);
  if (!res.ok) throw new Error('Failed to load knowledge graph');
  return res.json();
}

export async function fetchContradictions(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/intelligence/contradictions`);
  if (!res.ok) throw new Error('Failed to load contradictions');
  return res.json();
}

export async function fetchCredibility(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/intelligence/credibility`);
  if (!res.ok) throw new Error('Failed to load credibility assessments');
  return res.json();
}

export async function generateReport(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/report/generate`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to generate report');
  return res.json();
}

export async function fetchReport(sessionId) {
  const res = await fetch(`${API_BASE}/sessions/${sessionId}/report`);
  if (!res.ok) throw new Error('Failed to fetch report');
  return res.json();
}

export async function queryMemory(query, sessionId) {
  const res = await fetch(`${API_BASE}/memory/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, session_id: sessionId })
  });
  if (!res.ok) throw new Error('Failed to query research memory');
  return res.json();
}

export async function checkWebsiteChange(contentId) {
  const res = await fetch(`${API_BASE}/monitor/check`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ content_id: contentId })
  });
  if (!res.ok) throw new Error('Failed to check website changes');
  return res.json();
}


