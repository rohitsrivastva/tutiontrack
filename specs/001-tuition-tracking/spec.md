# Feature Specification: TutionTrack - Home Tuition Tracker

**Feature Branch**: `001-tuition-tracking`
**Created**: 2026-04-09
**Status**: Draft
**Input**: "A simple web app for my wife who gives home tuition to a small number of students (under 10). She needs to track which days each student comes and how much they are charged per session."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Manage Students (Priority: P1)

Wife opens the app and adds a new student by entering their name and the per-session fee (e.g., "Aarav - Rs 500/class"). She can see a list of all her students, edit their details, or mark them inactive if they stop coming. The student list is the home screen.

**Why this priority**: Without students in the system, nothing else works.

**Independent Test**: Add a student, see them in the list, edit the fee, verify changes.

**Acceptance Scenarios**:

1. **Given** the app is open, **When** she adds a student with name and fee, **Then** the student appears in the list
2. **Given** a student exists, **When** she edits the fee amount, **Then** the updated fee is saved
3. **Given** a student is no longer coming, **When** she marks them inactive, **Then** they are hidden from the main view but data is preserved

---

### User Story 2 - Mark Daily Attendance (Priority: P2)

Wife opens the attendance page for today. She sees a list of all active students with checkboxes. She ticks the students who came today and submits. She can also go to a past date and correct attendance. For each student, she can view a monthly calendar showing which days they attended.

**Why this priority**: Attendance is the core daily action — it drives the billing.

**Independent Test**: Mark 3 students as present today, view attendance for the month, verify the 3 marks show up on today's date.

**Acceptance Scenarios**:

1. **Given** today's attendance page, **When** she checks students who came and submits, **Then** attendance is recorded for today
2. **Given** she made a mistake, **When** she revisits today's date, **Then** she can uncheck/check students and update
3. **Given** a student's profile page, **When** she views the monthly calendar, **Then** attended days are highlighted

---

### User Story 3 - Track Payments & Dues (Priority: P3)

For each student, the app shows: total classes attended this month, amount owed (classes x per-session fee), payments received, and balance due. She can record a payment (amount + date). A summary view shows all students with their current month's dues at a glance.

**Why this priority**: Payment tracking closes the loop — attendance drives charges, payments settle them.

**Independent Test**: Student attended 10 classes at Rs 500 each. Record a payment of Rs 3000. Verify balance shows Rs 2000 remaining.

**Acceptance Scenarios**:

1. **Given** a student attended 10 classes this month at Rs 500/class, **When** she views the student's page, **Then** it shows "10 classes, Rs 5000 due"
2. **Given** Rs 5000 is due, **When** she records a payment of Rs 3000, **Then** balance shows Rs 2000 remaining
3. **Given** multiple students, **When** she views the summary page, **Then** each student shows classes attended, amount due, paid, and balance for the current month

---

### Edge Cases

- What happens if a student's fee changes mid-month? (Use new fee for future classes, old fee for already-attended classes — or simpler: apply current fee to all classes in the month)
- What if attendance is marked twice for the same student on the same date? (Prevent duplicates)
- What if a payment exceeds the amount due? (Allow it — treat as advance)

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow adding students with name and per-session fee
- **FR-002**: System MUST allow editing student name, fee, and active/inactive status
- **FR-003**: System MUST show a daily attendance view with checkboxes for all active students
- **FR-004**: System MUST allow marking/unmarking attendance for any date (including past dates)
- **FR-005**: System MUST prevent duplicate attendance for the same student on the same date
- **FR-006**: System MUST calculate monthly dues as: (classes attended in month) x (per-session fee)
- **FR-007**: System MUST allow recording payments with amount and date
- **FR-008**: System MUST show balance = dues - payments for each student per month
- **FR-009**: System MUST show a monthly summary of all students with attendance count, dues, paid, balance
- **FR-010**: System MUST work on mobile browsers (responsive design)

### Key Entities

- **Student**: Name, per-session fee, active/inactive status
- **Attendance**: Links a student to a date (present on that day)
- **Payment**: Amount, date, linked to a student

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Adding a student or marking attendance takes under 10 seconds
- **SC-002**: Monthly dues calculation is always accurate (classes x fee = total)
- **SC-003**: App loads and is usable on a mobile phone browser
- **SC-004**: App runs with a single command, no external database server needed

## Assumptions

- Single user (wife) — no login/authentication needed
- Under 10 students at any time
- Indian Rupees, but currency is just a display label
- Fee is per session/class and currently the same for all classes a student attends
- "Month" means calendar month for billing purposes
- App will run on the home network or laptop (localhost)
