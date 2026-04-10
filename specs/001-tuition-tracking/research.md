# Research: TutionTrack

Technical decisions and rationale for the implemented solution. The overriding principle is **keep it simple** -- this is a personal tool for one user managing fewer than 10 students.

## Decision 1: Backend Framework

- **Decision**: FastAPI with Python 3.12
- **Rationale**: FastAPI provides automatic request validation, dependency injection for database sessions, and serves both HTML templates and form submissions cleanly. Lightweight enough for a single-file app.
- **Alternatives considered**: Django (heavier than needed), Flask (viable but less built-in validation), Express.js (would split language from data layer)

## Decision 2: Database

- **Decision**: SQLite with SQLAlchemy 2.x ORM
- **Rationale**: SQLite requires zero configuration -- no external server, no Docker, no setup. A single file (`tutiontrack.db`) stores everything. SQLAlchemy 2.x provides type-safe models with `Mapped` columns. For under 10 students, SQLite is more than sufficient.
- **Alternatives considered**: PostgreSQL (requires running a server), MySQL (same issue), JSON file (no relational queries)

## Decision 3: Frontend Approach

- **Decision**: Server-rendered HTML with Jinja2 templates + Tailwind CSS via CDN
- **Rationale**: No build step, no Node.js, no JavaScript framework. Pages render instantly. Tailwind via CDN keeps styling simple without a bundler.
- **Alternatives considered**: React SPA (overkill), Vue.js (same complexity concerns), HTMX (adds JS dependency for minimal gain)

## Decision 4: Authentication

- **Decision**: None -- no login, no auth
- **Rationale**: Single user running on localhost/home network. Authentication adds complexity with zero benefit.

## Decision 5: Financial Calculations

- **Decision**: Python `Decimal` type in code, SQLAlchemy `Numeric(10,2)` in database
- **Rationale**: Floating-point arithmetic causes rounding errors with money. Decimal/Numeric provides exact arithmetic.

## Decision 6: CSS/UI

- **Decision**: Tailwind CSS via CDN
- **Rationale**: Utility-first CSS provides responsive, clean design with zero build tooling. Mobile-responsive via utility classes.

## Decision 7: Subject-based Fee Model

- **Decision**: Separate Subject table, StudentSubject join table with per-subject fee, Attendance links to subject
- **Rationale**: Rates are per subject, not per class. A student can take multiple subjects (Math, English, Hindi) with different fees for each. Attendance tracks which subject was attended to calculate accurate per-subject dues. The StudentSubject table allows the same subject to have different fees for different students.
- **Alternatives considered**: Single fee per student (doesn't support per-subject rates), fee on Subject table (wouldn't allow student-specific rates)

## Decision 8: Attendance Model

- **Decision**: Delete-and-recreate pattern for daily attendance saves
- **Rationale**: When saving attendance for a date, all existing records for active students on that date are deleted, then new records are created for checked student-subject pairs. This avoids complex diff logic and handles both marking and unmarking cleanly.
- **Alternatives considered**: Upsert pattern (more complex SQL), individual toggle API (requires JavaScript)
