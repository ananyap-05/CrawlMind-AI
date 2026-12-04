@echo off
title CrawlMind AI - Benchmark and Test Suite
echo Running CrawlMind AI Concurrency & Benchmark Suite...
cd backend
set PYTHONPATH=.
venv\Scripts\python.exe scripts\verify_system.py
echo.
echo Running Automated Unit Tests...
venv\Scripts\pytest.exe tests -v
pause
