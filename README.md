# CrawlMind AI: Autonomous Multithreaded Web Crawling & Research Intelligence Platform

**B.Tech Mini-Project in Operating Systems, Concurrency & AI Engineering**  
**Core OS Topic:** Multithreaded Web Crawler with Atomic Synchronization, Crash Recovery, and Adaptive Resource Allocation.

---

## 1. Project Overview

**CrawlMind AI** is an intelligent web crawling platform demonstrating core **Operating Systems concepts** (multithreading, mutual exclusion locks, priority queue scheduling, persistent state machines, and crash recovery) paired with an autonomous research layer.

Traditional student crawlers are either single-threaded (blocking on network I/O) or naive multithreaded scrapers that lose state upon interruption and suffer from severe race conditions. **CrawlMind AI** solves this with:
1. **`ThreadPoolExecutor` Worker Pool:** Highly concurrent worker threads overlapping network I/O latency.
2. **Atomic URL Claiming:** Mutex locks (`threading.Lock`) prevent race conditions so no two threads ever claim the same URL.
3. **Persistent SQLite WAL Database:** All queue states (`pending`, `crawling`, `completed`, `failed`) are stored in SQLite using **Write-Ahead Logging (WAL)**. If interrupted or crashed, sessions resume immediately without re-crawling completed work.
4. **SSRF & Security Defense:** Rejects private IP ranges (`127.0.0.1`, `192.168.x.x`), localhost, and non-HTTP schemes.
5. **AI Autonomous Research Agent:** Decomposes queries into academic subtopics, computes live research coverage, flags gaps, extracts contradictions, rates source credibility, and generates citation-verified reports.
6. **Real-Time React 18 Studio:** Dark-mode SaaS interface displaying animated worker threads, live pages/minute throughput, latency charts, an interactive concept knowledge graph, and empirical benchmarking.

---

## 2. Operating Systems Concepts Implemented

| OS Concept | How CrawlMind AI Demonstrates It |
| :--- | :--- |
| **Concurrency vs Parallelism** | Demonstrates I/O-bound concurrency using worker pools (`ThreadPoolExecutor`) overlapping network socket wait times. |
| **Mutual Exclusion & Locks** | Implements `threading.Lock` around the shared priority queue to guarantee atomic URL claims and prevent race conditions. |
| **Priority Scheduling** | Heap-based priority queue scheduling URLs based on research relevance and crawl depth. |
| **Thread Synchronization Events** | Uses `threading.Event` to pause, resume, and gracefully stop threads without corrupting state. |
| **Starvation & Overload Prevention** | Implements per-domain rate limiting with fine-grained domain locks so one slow website never blocks crawling on other domains. |
| **State Persistence & Crash Recovery**| Relational database Write-Ahead Logging (WAL) state machine allowing instant resumption after sudden termination. |

---

## 3. Complete Functional Modules Implemented

- **Module 1: AI Autonomous Research Agent:** Decomposes research topics into structured academic subtopics with human review and approval before crawling.
- **Module 2: Multithreaded Web Crawler:** Concurrent downloads via `ThreadPoolExecutor`, priority URL queue, atomic claiming, and deduplication.
- **Module 3: Adaptive Multithreading Controller:** Live worker adjustments based on moving-average response times and HTTP 429/5xx error rates.
- **Module 4: Crawl Budget Manager:** Enforces hard caps on pages, depth, duration, and AI requests to prevent runaway loops.
- **Module 5: Smart Content Extraction:** Clean HTML parsing via BeautifulSoup, script/ad removal, link discovery, and SHA-256 duplicate content detection.
- **Module 6: AI Research Gap Detector:** Computes mathematical coverage percentages and explains insufficiently covered areas.
- **Module 7: Source Credibility Assessment:** Transparent confidence tiering (`higher`, `moderate`, `lower`) evaluating publisher domain, citations, author presence, and opinion bias.
- **Module 8: Contradiction Detection:** Extracts metric claims across independent sources and flags numeric discrepancies and divergent timelines with original URLs.
- **Module 9 & 10: Knowledge Graph Generator:** Extracts concepts and evidence-backed semantic relationships (`accelerates`, `utilizes`, `limits`) for interactive network visualization.
- **Module 11: Evidence Verification Engine:** Validates that 100% of claims are traceable to stored database documents and authentic URLs.
- **Module 12: Research Report Generator:** Synthesizes an executive research report in formatted Markdown with one-click PDF export.
- **Module 13: Website Change Intelligence:** Recrawls monitored pages, detects text additions/removals using `difflib`, and logs version history.
- **Module 14: Research Memory:** Queries past research sessions to answer follow-up questions without repeating crawls.
- **Module 15: Crawl Recovery & Fault Tolerance:** Database-backed state machine restoring unfinished sessions after server restart.
- **Module 16: AI Agent Safety Controller:** Validates all agent tool invocations, sanitizes untrusted webpage text against prompt injection, and operates even offline.

---

## 4. Quick Start Guide (Windows)

### Option A: Using One-Click Batch Scripts
1. **Start Backend:** Double-click [`run_backend.bat`](file:///c:/Users/LENOVO/OneDrive/Desktop/Crawlmind%20AI/run_backend.bat) (starts FastAPI on `http://127.0.0.1:8000`).
2. **Start Frontend:** Double-click [`run_frontend.bat`](file:///c:/Users/LENOVO/OneDrive/Desktop/Crawlmind%20AI/run_frontend.bat) (starts React Vite dev server on `http://localhost:5173`).
3. **Run Benchmarks:** Double-click [`run_benchmarks.bat`](file:///c:/Users/LENOVO/OneDrive/Desktop/Crawlmind%20AI/run_benchmarks.bat) to run the automated unit tests and empirical speedup evaluation.

---

### Option B: Using Terminal Commands

#### 1. Backend Setup & Startup
```powershell
# Navigate to backend directory
cd backend

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the FastAPI server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
*Backend Swagger Docs will be available at:* [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

#### 2. Frontend Startup
```powershell
# Navigate to frontend directory in a new terminal
cd frontend

# Launch Vite development server
npm run dev
```
*Frontend Dashboard will be available at:* [http://localhost:5173](http://localhost:5173)

---

## 5. Running Tests & Empirical Benchmarks

To execute the automated unit test suite and empirical multithreading speedup test:
```powershell
cd backend
$env:PYTHONPATH="."
.\venv\Scripts\python.exe scripts\verify_system.py
.\venv\Scripts\pytest.exe tests -v
```

**Measured Benchmark Results:**
- **Single-Threaded Crawl (1 Worker):** 2.026 seconds
- **Multithreaded Crawl (4 Workers):** 0.625 seconds
- **Empirical Speedup Factor:** **3.24x Faster!**

---

## 6. Live Demonstration Scenario for Evaluators & Viva

1. **Launch the Web Application:** Open `http://localhost:5173`.
2. **Show the Main Dashboard:** Explain the live backend metrics (Research Sessions, Discovered URLs, Pages Crawled, Active Concurrency).
3. **Create a New Research Session with AI Plan Review:**
   - Click **"New Research"**.
   - Click **"Draft AI Research Plan"**: Show how the AI Agent decomposes the research topic into structured subtopics before crawling.
   - Point out that the user can add, edit, or delete subtopics (Human-in-the-Loop requirement).
   - Configure **4 Worker Threads**, **Max Pages Budget: 15**, **Crawl Depth: 1**.
   - Click **"Approve Plan & Launch Crawler"**.
4. **Demonstrate Live Concurrency (Live Crawling Studio):**
   - Point out active worker threads (`Worker-01`, `Worker-02`, etc.) claiming URLs simultaneously.
   - Show live throughput (pages/min) and average latency.
   - Click **"Pause Workers"**: Demonstrate thread synchronization (`threading.Event`) halting workers without state loss.
   - Click **"Resume Threads"**: Show worker threads immediately resuming from the exact queue position.
5. **Demonstrate AI Intelligence & Gap Detection:**
   - Open the **"AI Intelligence & Gaps"** tab.
   - Show overall coverage percentage and subtopic evidence progress bars.
   - Point out detected **Research Gaps** and the transparent mathematical explanation.
   - Click the **"Knowledge Graph"** sub-tab to show concepts and relationships.
   - Click the **"Contradictions"** sub-tab to show conflicting claims across sources with contextual explanations.
   - Click the **"Source Credibility"** sub-tab to display Higher/Moderate/Lower confidence tiers.
6. **Generate & Export Verified Research Report:**
   - Click the **"Verified Report"** tab.
   - Click **"Generate Full Report"** to view executive summary and subtopic evidence.
   - Click **"Export / Print PDF"** to demonstrate one-click PDF generation with 100% verified citations.
7. **Demonstrate OS Benchmarks:**
   - Open the **"OS Benchmarks"** tab.
   - Click **"Run Live Benchmark"** to show actual measured speedup numbers demonstrating the 3x–6x acceleration of multithreading over single-threaded execution.
