# TutionTrack

A simple home tuition tracker built for managing students, daily attendance, and monthly payment dues. Designed as a single-user tool for tracking a small number of private tuition students.

## Features

- **Student Management** -- Add, edit, and deactivate students with per-session fees
- **Daily Attendance** -- Mark students present/absent for any date with checkboxes
- **Payment Tracking** -- Record payments, calculate dues (classes x fee), and view balance
- **Monthly Summary** -- Overview of all students with classes attended, dues, payments, and balance
- **Mobile-Friendly** -- Responsive design that works on phone browsers

## Tech Stack

| Layer | Choice |
|-------|--------|
| Backend | Python 3.12 + FastAPI |
| ORM | SQLAlchemy 2.x |
| Database | SQLite (single file, zero config) |
| Templates | Jinja2 + Tailwind CSS (CDN) |
| Testing | pytest + httpx |

## Quick Start

### Prerequisites

- Python 3.12+

### Install & Run

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

The app will be available at **http://localhost:8000**.

The SQLite database (`tutiontrack.db`) is created automatically on first run.

### Run Tests

```bash
pip install pytest httpx
pytest tests/ -v
```

## Project Structure

```
tutiontrack/
├── app.py                  # FastAPI app, routes, entry point
├── models.py               # SQLAlchemy models (Student, Attendance, Payment)
├── database.py             # SQLite engine + session factory
├── requirements.txt        # Python dependencies
├── templates/
│   ├── base.html           # Shared layout with navigation
│   ├── students.html       # Student list (home page)
│   ├── student_form.html   # Add / edit student form
│   ├── student_detail.html # Student profile, calendar, payments
│   ├── attendance.html     # Daily attendance checkboxes
│   └── summary.html        # Monthly summary of all students
├── static/
│   └── style.css           # Custom CSS (minimal -- Tailwind handles most)
├── tests/
│   ├── conftest.py         # Test fixtures (in-memory DB, client)
│   └── test_app.py         # Full test suite
└── specs/                  # Specification artifacts (spec-driven dev)
```

## Data Model

Three tables:

- **Student** -- `name`, `fee_per_session` (Decimal), `is_active`, `created_at`
- **Attendance** -- `student_id`, `date` (unique per student per day)
- **Payment** -- `student_id`, `amount` (Decimal), `date`, `note`, `created_at`

## How It Works

1. **Add students** with their name and per-session fee
2. **Mark attendance daily** using the checkbox view
3. **View any student's profile** to see the monthly calendar, dues, and payment history
4. **Record payments** directly on the student detail page
5. **Check the monthly summary** to see totals across all students

### Dues Calculation

```
Monthly Dues  = Classes Attended This Month  x  Fee Per Session
Balance       = Monthly Dues  -  Payments This Month
```

## Assumptions

- Single user (no authentication)
- Under 10 students
- Indian Rupees (display label only)
- Fee is per session, same for all classes of a student
- "Month" = calendar month
- Runs on localhost / home network
