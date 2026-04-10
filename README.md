# TutionTrack

A simple home tuition tracker built for managing students, per-subject attendance, and monthly payment dues. Designed as a single-user tool for tracking a small number of private tuition students who each take one or more subjects.

## Features

- **Subject Management** -- Define shared subjects (Math, English, Hindi, etc.)
- **Student Management** -- Add students and enrol them in subjects with monthly fees
- **Daily Attendance by Subject** -- Mark which subject each student attended on a given day
- **Payment Tracking** -- Monthly fees with automatic deductions for absent days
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
│   └── test_app.py         # Full test suite (64 tests)
└── specs/                  # Specification artifacts (spec-driven dev)
```

## Data Model

Five tables:

- **Subject** -- `name` (unique), `is_active`
- **Student** -- `name`, `is_active`, `created_at`
- **StudentSubject** -- `student_id`, `subject_id`, `monthly_fee` (Decimal) -- links students to subjects with monthly rates
- **Attendance** -- `student_id`, `subject_id`, `date` (unique per student+subject per day)
- **Payment** -- `student_id`, `amount` (Decimal), `date`, `note`, `created_at`

## How It Works

1. **Add subjects** (Math, English, Hindi, etc.) -- these are shared across all students
2. **Add students** and enrol them in subjects with monthly fees
3. **Mark attendance daily** -- for each student, check the subject(s) they attended
4. **View any student's profile** to see the monthly calendar, deduction breakdown, and payment history
5. **Record payments** directly on the student detail page
6. **Check the monthly summary** to see totals across all students

### Dues Calculation

```
Total Class Days  = Days the subject's class was held this month (auto-counted from attendance)
Absent Days       = Total Class Days  -  Student's Attended Days
Per-Day Rate      = Monthly Fee  /  Total Class Days
Deduction         = Absent Days  x  Per-Day Rate
Net Subject Dues  = Monthly Fee  -  Deduction
Total Monthly Dues = Sum of Net Subject Dues
Balance           = Total Monthly Dues  -  Payments This Month
```

**Example**: Aarav takes Math (Rs 5,000/mo) and English (Rs 6,000/mo).
This month there were 12 Math classes and 10 English classes.
Aarav attended 12 Math (no absences) and 8 English (2 absent).
- Math: Rs 5,000 (full fee, no deduction)
- English deduction: 6,000/10 x 2 = Rs 1,200. Net = Rs 4,800
- Total dues: Rs 9,800
- If he paid Rs 5,000, balance = Rs 4,800

## Assumptions

- Single user (no authentication)
- Under 10 students
- Indian Rupees (display label only)
- Fee is per subject per month (different subjects can have different monthly rates)
- If a student misses a class, the proportional per-day amount is deducted from the monthly fee
- A student typically takes one subject per day but can take multiple
- "Month" = calendar month
- Runs on localhost / home network
