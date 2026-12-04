.@echo off
title CrawlMind AI - Backend Server (FastAPI)
echo Starting CrawlMind AI Backend on http://127.0.0.1:8000 ...
cd backend
set PYTHONPATH=.
venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
pause
