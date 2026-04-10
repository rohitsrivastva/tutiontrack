# Research: TutionTrack

Technical decisions and rationale for the implemented solution. The overriding principle is **keep it simple** — this is a personal tool for one user managing fewer than 10 students.

## Decision 1: Backend Framework

- **Decision**: FastAPI with Python 3.12
- **Rationale**: FastAPI provides automatic request validation, dependency injection for database sessions, and serves both HTML templates and form submissions cleanly. Lightweight enough for a single-file app.
- **Alternatives considered**: Django (heavier than needed, brings ORM/admin we don't use), Flask (viable but less built-in validation), Express.js (would split language from data layer)

## Decision 2: Database

- **Decision**: SQLite with SQLAlchemy 2.x ORM
- **Rationale**: SQLite requires zero configuration — no external server, no Docker, no setup. A single file (`tutiontrack.db`) stores everything. SQLAlchemy 2.x provides type-safe models with `Mapped` columns. For under 10 students, SQLite is more than sufficient.
- **Alternatives considered**: PostgreSQL (requires running a server — violates "easy to run" principle), MySQL (same issue), JSON file (no relational queries)

## Decision 3: Frontend Approach

- **Decision**: Server-rendered HTML with Jinja2 templates + Tailwind CSS via CDN
- **Rationale**: No build step, no Node.js, no JavaScript framework. Pages render instantly. Tailwind via CDN keeps styling simple without a bundler. For a single-user form-based app, server-side rendering is simpler and faster to develop.
- **Alternatives considered**: React SPA (overkill — adds build tooling, API layer, state management), Vue.js (same complexity concerns), HTMX (viable but adds a JS dependency for minimal gain)

## Decision 4: Authentication

- **Decision**: None — no login, no auth
- **Rationale**: Single user (the tutor's wife) running on localhost/home network. Authentication adds complexity with zero benefit for this use case.
- **Alternatives considered**: Basic HTTP auth (unnecessary), JWT (unnecessary), session cookies (unnecessary)

## Decision 5: Financial Calculations

- **Decision**: Python `Decimal` type in code, SQLAlchemy `Numeric(10,2)` in database
- **Rationale**: Floating-point arithmetic causes rounding errors with money (e.g. `0.1 + 0.2 ≠ 0.3`). Decimal/Numeric provides exact arithmetic. All calculations (dues, balance) happen server-side in Python.
- **Alternatives considered**: Integer cents (works but less readable), plain float (unacceptable for money)

## Decision 6: CSS/UI

- **Decision**: Tailwind CSS via CDN
- **Rationale**: Utility-first CSS provides responsive, clean design with zero build tooling. CDN link in `base.html` is the entire setup. Mobile-responsive design achieved purely through Tailwind utility classes.
- **Alternatives considered**: Bootstrap (heavier, opinionated design), custom CSS (too much effort), Material UI (requires React)

## Decision 7: Attendance Model

- **Decision**: Delete-and-recreate pattern for daily attendance saves
- **Rationale**: When saving attendance for a date, all existing records for active students on that date are deleted, then new records are created for checked students. This avoids complex diff logic and handles both marking and unmarking cleanly.
- **Alternatives considered**: Upsert pattern (more complex SQL), individual toggle API (requires JavaScript)
