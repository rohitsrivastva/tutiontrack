<!-- Sync Impact Report
  Version change: 0.0.0 → 1.0.0
  Complete rewrite - previous enterprise version replaced with home tuition tracker
-->

# TutionTrack Constitution

## Core Principles

### I. Keep It Simple

This is a personal tool for one user managing under 10 students. Every decision MUST favor simplicity over scalability. No enterprise patterns, no microservices, no complex auth. One Python process, one SQLite file, server-rendered HTML pages.

**Rationale**: Overengineering a personal tool makes it harder to maintain and modify.

### II. Accuracy First

Attendance counts and payment amounts MUST be correct. Use integer amounts (paise/cents) or Decimal for money — never floating-point. Every attendance record ties to a specific date.

**Rationale**: The whole point of the app is reliable record-keeping.

### III. Easy to Use

Pages MUST be clean, mobile-friendly, and require minimal clicks. Your wife should be able to mark attendance or record a payment in under 10 seconds on her phone.

**Rationale**: If the app is harder than a notebook, it won't get used.

### IV. Easy to Run

The app MUST run with a single command (`python app.py` or similar). No Docker, no PostgreSQL server, no build step. SQLite file for storage, Tailwind via CDN, everything self-contained.

**Rationale**: Minimal setup means it can run on any laptop without DevOps knowledge.

## Governance

This constitution is intentionally minimal. Change it when the app needs grow.

**Version**: 1.0.0 | **Ratified**: 2026-04-09 | **Last Amended**: 2026-04-09
