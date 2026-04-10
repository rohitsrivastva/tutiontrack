# Feature Specification: TutionTrack - Home Tuition Tracker

**Feature Branch**: `001-tuition-tracking`
**Created**: 2026-04-09
**Updated**: 2026-04-10
**Status**: Implemented
**Input**: "A simple web app for my wife who gives home tuition to a small number of students (under 10). She needs to track which days each student comes, which subject they study, and how much they are charged per subject per session."

## User Scenarios & Testing *(mandatory)*

### User Story 0 - Manage Subjects (Priority: P0)

Wife opens the Subjects page and adds the subjects she teaches (e.g., Mathematics, English, Hindi). Subjects are shared across all students. She can edit a subject name or deactivate it.

**Why this priority**: Subjects must exist before students can enrol in them.

**Acceptance Scenarios**:

1. **Given** the Subjects page, **When** she adds "Mathematics", **Then** it appears in the list
2. **Given** a subject exists, **When** she edits the name, **Then** the change is saved
3. **Given** a subject is no longer taught, **When** she deactivates it, **Then** it stops appearing in student forms

---

### User Story 1 - Manage Students (Priority: P1)

Wife opens the app and adds a new student by entering their name and selecting which subjects the student takes, with a per-subject fee (e.g., "Aarav — Maths Rs 500, English Rs 600"). She can see a list of all her students with their enrolled subjects, edit their details, or mark them inactive if they stop coming. The student list is the home screen.

**Why this priority**: Without students in the system, nothing else works.

**Independent Test**: Add a student with two subjects, see them in the list with subject badges, edit the fee for one subject, verify changes.

**Acceptance Scenarios**:

1. **Given** the app is open, **When** she adds a student with name and at least one subject with fee, **Then** the student appears in the list with subject badges
2. **Given** a student exists, **When** she changes a subject fee or adds/removes subjects, **Then** the changes are saved
3. **Given** a student is no longer coming, **When** she marks them inactive, **Then** they are hidden from the main view but data is preserved

---

### User Story 2 - Mark Daily Attendance by Subject (Priority: P2)

Wife opens the attendance page for today. She sees a list of all active students, and under each student, checkboxes for their enrolled subjects. She ticks the subject each student studied today (a student usually takes one subject per day, e.g. Maths on Monday, English on Wednesday). She can also go to a past date and correct attendance. For each student, she can view a monthly calendar showing which days they attended and hover to see the subject.

**Why this priority**: Attendance is the core daily action — it drives the billing.

**Independent Test**: Mark student as present for Maths today, view attendance for the month, verify the mark shows up on today's date with "Mathematics" tooltip.

**Acceptance Scenarios**:

1. **Given** today's attendance page, **When** she checks subjects for students who came and submits, **Then** attendance is recorded with the subject
2. **Given** she made a mistake, **When** she revisits today's date, **Then** she can change subject selections and update
3. **Given** a student's profile page, **When** she views the monthly calendar, **Then** attended days are highlighted and show the subject on hover

---

### User Story 3 - Track Payments & Dues by Subject (Priority: P3)

For each student, the app shows a per-subject breakdown: classes attended per subject this month, fee per subject, dues per subject, total dues, payments received, and balance due. She can record a payment (amount + date). A summary view shows all students with their current month's dues at a glance.

**Why this priority**: Payment tracking closes the loop — attendance drives charges, payments settle them.

**Independent Test**: Student attended 5 Maths classes at Rs 500 each and 3 English classes at Rs 600 each. Total dues = 2500 + 1800 = Rs 4300. Record a payment of Rs 3000. Verify balance shows Rs 1300 remaining.

**Acceptance Scenarios**:

1. **Given** a student attended 5 Maths classes (@ 500) and 3 English (@ 600), **When** she views the student's page, **Then** it shows per-subject breakdown and total dues of Rs 4300
2. **Given** Rs 4300 is due, **When** she records a payment of Rs 3000, **Then** balance shows Rs 1300 remaining
3. **Given** multiple students, **When** she views the summary page, **Then** each student shows total classes, dues, paid, and balance for the current month

---

### Edge Cases

- What happens if a student's subject fee changes mid-month? (Apply current fee to all classes in the month)
- What if attendance is marked twice for the same student+subject on the same date? (Prevent duplicates via unique constraint)
- What if a payment exceeds the amount due? (Allow it — treat as advance)
- What if a student takes multiple subjects on the same day? (Allowed — each subject is an independent attendance record)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow adding subjects with a unique name
- **FR-002**: System MUST allow editing subject name and active/inactive status
- **FR-003**: System MUST allow adding students with name and at least one subject with per-subject fee
- **FR-004**: System MUST allow editing student name, subject enrolments, per-subject fees, and active/inactive status
- **FR-005**: System MUST show a daily attendance view with per-subject checkboxes for all active students
- **FR-006**: System MUST allow marking/unmarking subject attendance for any date (including past dates)
- **FR-007**: System MUST prevent duplicate attendance for the same student+subject on the same date
- **FR-008**: System MUST calculate monthly dues as: sum over subjects of (subject classes attended x subject fee)
- **FR-009**: System MUST allow recording payments with amount and date
- **FR-010**: System MUST show balance = total dues - payments for each student per month
- **FR-011**: System MUST show a monthly summary of all students with attendance count, dues, paid, balance
- **FR-012**: System MUST work on mobile browsers (responsive design)

### Key Entities

- **Subject**: Name, active/inactive status (shared across students)
- **Student**: Name, active/inactive status
- **StudentSubject**: Links a student to a subject with a per-subject fee
- **Attendance**: Links a student + subject to a date (present for that subject on that day)
- **Payment**: Amount, date, optional note, linked to a student

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Adding a student or marking attendance takes under 10 seconds
- **SC-002**: Monthly dues calculation is always accurate (sum of per-subject classes x fee = total)
- **SC-003**: App loads and is usable on a mobile phone browser
- **SC-004**: App runs with a single command, no external database server needed

## Assumptions

- Single user (wife) — no login/authentication needed
- Under 10 students at any time
- Indian Rupees, but currency is just a display label
- Fee is per subject per session (different subjects can have different rates for the same student)
- A student typically takes one subject per day but can take multiple
- "Month" means calendar month for billing purposes
- App will run on the home network or laptop (localhost)
