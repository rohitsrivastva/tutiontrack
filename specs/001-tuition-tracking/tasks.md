# Tasks: TutionTrack - Home Tuition Tracker

**Input**: Design documents from `specs/001-tuition-tracking/`

## Phase 1: Setup

- [ ] T001 Create requirements.txt with FastAPI, uvicorn, sqlalchemy, jinja2, python-multipart
- [ ] T002 Create database.py with SQLite engine and session
- [ ] T003 Create models.py with Student, Attendance, Payment tables
- [ ] T004 Create templates/base.html with Tailwind CDN, nav bar, mobile-friendly layout

---

## Phase 2: US1 - Student Management (P1 MVP)

**Goal**: Add/edit/list students with name and per-session fee

- [ ] T005 [US1] Add student routes (list, add, edit) in app.py
- [ ] T006 [US1] Create templates/students.html — student list (home page)
- [ ] T007 [US1] Create templates/student_form.html — add/edit student form
- [ ] T008 [US1] Test: add student, edit fee, mark inactive

---

## Phase 3: US2 - Attendance Tracking (P2)

**Goal**: Mark daily attendance, view monthly attendance per student

- [ ] T009 [US2] Add attendance routes (daily view, mark/unmark) in app.py
- [ ] T010 [US2] Create templates/attendance.html — daily checkboxes with date picker
- [ ] T011 [US2] Add attendance calendar to student detail page in templates/student_detail.html
- [ ] T012 [US2] Test: mark attendance, change date, verify calendar

---

## Phase 4: US3 - Payments & Dues (P3)

**Goal**: Record payments, show dues (classes x fee), show balance

- [ ] T013 [US3] Add payment routes (record, list per student) in app.py
- [ ] T014 [US3] Add payment form and dues display to templates/student_detail.html
- [ ] T015 [US3] Create templates/summary.html — monthly summary all students
- [ ] T016 [US3] Test: dues calculation, record payment, verify balance

---

## Phase 5: Polish

- [ ] T017 Create app.py entry point with `if __name__` block and table auto-creation
- [ ] T018 Add .gitignore (*.db, __pycache__, .venv)
- [ ] T019 Create README.md with setup and run instructions
- [ ] T020 Full manual test: add student, mark attendance, record payment, check summary
