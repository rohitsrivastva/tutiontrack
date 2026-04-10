# Quickstart: TutionTrack

## Prerequisites

- Python 3.12+

That's it. No Docker, no PostgreSQL, no Node.js.

## Install & Run

```bash
# Install dependencies
pip install -r requirements.txt

# Start the server
python app.py
```

The app starts at **http://localhost:8000**. The SQLite database (`tutiontrack.db`) is created automatically on first run.

## Run Tests

```bash
# Install test dependencies
pip install pytest httpx

# Run the test suite (64 tests)
pytest tests/ -v
```

Tests use an in-memory SQLite database -- they don't touch `tutiontrack.db`.

## Getting Started

### Step 1: Add Subjects

1. Click **Subjects** in the navigation bar
2. Click **Add Subject**
3. Enter a subject name (e.g. "Mathematics", "English", "Hindi")
4. Repeat for each subject you teach

### Step 2: Add Students

1. Click **Students** (home page)
2. Click **Add Student**
3. Enter the student's name
4. Check the subjects they take and enter the monthly fee per subject (e.g. Maths Rs 500/mo, English Rs 600/mo)
5. Submit

### Step 3: Mark Daily Attendance

1. Click **Attendance** in the navigation bar
2. Select the date
3. For each student, check the subject(s) they attended today
4. Click **Save Attendance**

### Step 4: Record Payments

1. Click on a student from the home page
2. View the monthly calendar and per-subject dues breakdown
3. Scroll to the payment form; enter amount, date, optional note
4. Submit -- balance updates immediately

### Step 5: View Monthly Summary

1. Click **Summary** in the navigation bar
2. View totals across all active students
3. Use prev/next arrows to navigate between months

## Test Scenarios

### Scenario: Monthly Fee with Absence Deduction

1. Add subjects: Mathematics, English
2. Add student "Aarav" enrolled in Maths (Rs 5000/mo) and English (Rs 6000/mo)
3. Mark attendance: 5 days of Maths for Aarav, 5 days of Maths for another student, 3 days of English for both
4. Aarav attends all 5 Maths (no deduction) and 2 of 3 English (1 absent)
5. View student detail:
   - Maths: Rs 5000/mo, 5/5 classes, no deduction, net = Rs 5000
   - English: Rs 6000/mo, 2/3 classes, 1 absent, deduction = 6000/3 = Rs 2000, net = Rs 4000
   - Total dues = Rs 9000
6. Record payment of Rs 5000 -- balance should show Rs 4000

## Project Structure

```
tutiontrack/
├── app.py              # FastAPI app, all routes, entry point
├── models.py           # SQLAlchemy models (Subject, Student, StudentSubject, Attendance, Payment)
├── database.py         # SQLite engine + session factory
├── requirements.txt    # Python dependencies
├── templates/          # Jinja2 HTML templates (8 files)
├── static/             # CSS (Tailwind via CDN, minimal custom)
├── tests/              # pytest test suite (64 tests)
└── specs/              # Specification artifacts
```
