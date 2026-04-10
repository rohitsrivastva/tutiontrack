# TutionTrack

A simple home tuition tracker built for managing students, per-subject attendance, and monthly payment dues. Designed as a single-user tool for tracking a small number of private tuition students who each take one or more subjects.

## Features

- **Subject Management** -- Define shared subjects (Math, English, Hindi, etc.)
- **Student Management** -- Add students and enrol them in subjects with per-subject fees
- **Daily Attendance by Subject** -- Mark which subject each student attended on a given day
- **Payment Tracking** -- Record payments, calculate per-subject dues, and view balance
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
├── models.py               # SQLAlchemy models (Subject, Student, StudentSubject, Attendance, Payment)
├── database.py             # SQLite engine + session factory
├── requirements.txt        # Python dependencies
├── templates/
│   ├── base.html           # Shared layout with navigation
│   ├── subjects.html       # Subject list
│   ├── subject_form.html   # Add / edit subject
│   ├── students.html       # Student list (home page)
│   ├── student_form.html   # Add / edit student with subject enrolment
│   ├── student_detail.html # Student profile, calendar, per-subject dues, payments
│   ├── attendance.html     # Daily attendance with per-subject checkboxes
│   └── summary.html        # Monthly summary of all students
├── static/
│   └── style.css           # Custom CSS (minimal -- Tailwind handles most)
├── tests/
│   ├── conftest.py         # Test fixtures (in-memory DB, client)
│   └── test_app.py         # Full test suite (62 tests)
└── specs/                  # Specification artifacts (spec-driven dev)
```

## Data Model

Five tables:

- **Subject** -- `name` (unique), `is_active`
- **Student** -- `name`, `is_active`, `created_at`
- **StudentSubject** -- `student_id`, `subject_id`, `fee_per_session` (Decimal) -- links students to subjects with per-subject rates
- **Attendance** -- `student_id`, `subject_id`, `date` (unique per student+subject per day)
- **Payment** -- `student_id`, `amount` (Decimal), `date`, `note`, `created_at`

## How It Works

1. **Add subjects** (Math, English, Hindi, etc.) -- these are shared across all students
2. **Add students** and enrol them in subjects with per-subject fees
3. **Mark attendance daily** -- for each student, check the subject(s) they attended
4. **View any student's profile** to see the monthly calendar, per-subject dues breakdown, and payment history
5. **Record payments** directly on the student detail page
6. **Check the monthly summary** to see totals across all students

### Dues Calculation

```
Per-Subject Dues  = Subject Classes Attended This Month  x  Subject Fee
Total Monthly Dues = Sum of Per-Subject Dues
Balance           = Total Monthly Dues  -  Payments This Month
```

**Example**: Aarav takes Math (Rs 500) and English (Rs 600).
In April he attended 5 Math classes and 3 English classes.
- Math dues: 5 x 500 = Rs 2,500
- English dues: 3 x 600 = Rs 1,800
- Total dues: Rs 4,300
- If he paid Rs 3,000, balance = Rs 1,300

## Assumptions

- Single user (no authentication)
- Under 10 students
- Indian Rupees (display label only)
- Fee is per subject per session (different subjects can have different rates)
- A student typically takes one subject per day but can take multiple
- "Month" = calendar month
- Runs on localhost / home network
