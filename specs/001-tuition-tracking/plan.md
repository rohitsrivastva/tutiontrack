# Implementation Plan: TutionTrack - Home Tuition Tracker

**Branch**: `001-tuition-tracking` | **Date**: 2026-04-09 | **Spec**: specs/001-tuition-tracking/spec.md

## Summary

A simple single-process Python web app for tracking home tuition students, their attendance, and payments. Server-rendered HTML pages with Tailwind CSS (via CDN). SQLite for storage. No auth, no build step, no external services.

## Technical Context

**Language/Version**: Python 3.12
**Primary Dependencies**: FastAPI, Jinja2, uvicorn, SQLAlchemy (SQLite)
**Storage**: SQLite (single file, zero config)
**Testing**: pytest + httpx
**Target Platform**: Any laptop/phone browser, runs on localhost
**Project Type**: Server-rendered web app (monolith)

## Project Structure

```text
tutiontrack/
├── app.py                  # FastAPI app, routes, entry point
├── models.py               # SQLAlchemy models (Student, Attendance, Payment)
├── database.py             # SQLite engine + session
├── templates/
│   ├── base.html           # Shared layout (nav, Tailwind CDN)
│   ├── students.html       # Student list (home page)
│   ├── student_form.html   # Add/edit student form
│   ├── student_detail.html # Student profile: attendance calendar + payments
│   ├── attendance.html     # Daily attendance checkboxes
│   └── summary.html        # Monthly summary: all students dues/payments
├── static/
│   └── style.css           # Minimal custom CSS (if needed)
├── requirements.txt        # FastAPI, uvicorn, sqlalchemy, jinja2, python-multipart
├── tutiontrack.db          # SQLite database (auto-created)
└── tests/
    ├── conftest.py
    └── test_app.py
```

**Structure Decision**: Flat single-project layout. All Python in the root directory. No packages, no src/ folder. Maximum simplicity.

## Constitution Check

| Principle | Status |
|-----------|--------|
| I. Keep It Simple | PASS — flat structure, SQLite, no build step |
| II. Accuracy First | PASS — Decimal for fees, unique constraint on attendance |
| III. Easy to Use | PASS — mobile-friendly HTML, minimal clicks |
| IV. Easy to Run | PASS — `python app.py` starts everything |
