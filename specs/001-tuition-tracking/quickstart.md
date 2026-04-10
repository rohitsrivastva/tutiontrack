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

# Run the test suite
pytest tests/ -v
```

Tests use an in-memory SQLite database — they don't touch `tutiontrack.db`.

## Test Scenarios

### Scenario 1: Register a Student (US1)

1. Open http://localhost:8000
2. Click **Add Student**
3. Enter name (e.g. "Aarav Sharma") and fee per session (e.g. "500")
4. Submit — student appears in the home page list

### Scenario 2: Mark Daily Attendance (US2)

1. Click **Attendance** in the navigation bar
2. Select a date using the date picker
3. Check the boxes for students who were present
4. Click **Save Attendance**
5. Revisit the same date — checkboxes reflect saved state

### Scenario 3: Record a Payment (US3)

1. Click on a student from the home page
2. View the monthly calendar showing attended dates
3. Scroll to the payment form; enter amount (e.g. "3000"), date, optional note
4. Submit — balance updates immediately
5. Verify: if 10 classes at Rs 500 = Rs 5000 dues, paying Rs 3000 shows Rs 2000 balance

### Scenario 4: View Monthly Summary

1. Click **Summary** in the navigation bar
2. View totals across all active students
3. Use prev/next arrows to navigate between months

## Project Structure

```
tutiontrack/
├── app.py              # FastAPI app, all routes, entry point
├── models.py           # SQLAlchemy models (Student, Attendance, Payment)
├── database.py         # SQLite engine + session factory
├── requirements.txt    # Python dependencies
├── templates/          # Jinja2 HTML templates
├── static/             # CSS (Tailwind via CDN, minimal custom)
├── tests/              # pytest test suite
└── specs/              # Specification artifacts
```
