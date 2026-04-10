# Route Contracts: TutionTrack

TutionTrack is a **server-rendered** web application. All interactions use HTML forms and redirects — there is no JSON API. Routes return either HTML pages (`GET`) or redirect responses (`POST` → 303).

All monetary values use Python `Decimal` internally and are rendered as formatted text in templates.

---

## Subject Routes

### GET /subjects
**Subject list page.**

| Param | Type | Default | Notes |
|-------|------|---------|-------|
| message | string | "" | Flash success message |
| error | string | "" | Flash error message |

Response: HTML page listing all subjects (sorted by name) with active/inactive badges.

### GET /subjects/add
**Add subject form.**

Response: HTML form with name input.

### POST /subjects/add
**Create a new subject.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| name | string | yes | Trimmed; must be non-empty and unique |

Success: 303 redirect to `/subjects`.
Validation error: 303 redirect to `/subjects/add` with error.

### GET /subjects/{subject_id}/edit
**Edit subject form.**

Response: HTML form pre-filled with subject data. Includes is_active checkbox.

### POST /subjects/{subject_id}/edit
**Update a subject.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| name | string | yes | Trimmed; must be non-empty and unique |
| is_active | bool | no | Checkbox -- absent = false |

Success: 303 redirect to `/subjects`.
Validation error: 303 redirect to edit page with error.

---

## Student Routes

### GET /
**Home page — student list.**

| Param | Type | Default | Notes |
|-------|------|---------|-------|
| show_inactive | bool | false | Include deactivated students |
| message | string | "" | Flash success message |
| error | string | "" | Flash error message |

Response: HTML page listing all active students (sorted by name). Each student card shows name and monthly fees per subject.

### GET /students/add
**Add student form.**

Response: HTML form with name and subject enrolment checkboxes with monthly fee inputs.

### POST /students/add
**Create a new student with subject enrolments.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| name | string | yes | Trimmed; must be non-empty |
| subject_{id} | string | yes (at least one) | Checkbox for each enrolled subject |
| subject_fee_{id} | string | yes (per checked subject) | Monthly fee, must parse to Decimal > 0 |

Success: 303 redirect to `/` with success message.
Validation error: 303 redirect to `/students/add` with error in query string.

### GET /students/{student_id}/edit
**Edit student form.**

Response: HTML form with name input, is_active checkbox, and subject enrolment checkboxes with monthly fee fields. Shows all active subjects; enrolled subjects are pre-checked with existing fees.
Not found: 303 redirect to `/`.

### POST /students/{student_id}/edit
**Update an existing student with subject enrolments.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| name | string | yes | Trimmed; must be non-empty |
| is_active | bool | no | Checkbox -- absent = false |
| subject_{id} | string | yes (at least one) | Checkbox for each enrolled subject |
| subject_fee_{id} | string | yes (per checked subject) | Monthly fee, must parse to Decimal > 0 |

Success: 303 redirect to `/` with success message.
Validation error: 303 redirect to edit page with error.
Not found: 303 redirect to `/`.

### GET /students/{student_id}
**Student detail page with calendar and payments.**

| Param | Type | Default | Notes |
|-------|------|---------|-------|
| month | int | current month | 1–12 |
| year | int | current year | |
| message | string | "" | Flash message |
| error | string | "" | Flash error |

Response: HTML page showing:
- Student name and enrolled subjects with monthly fees
- Month navigation (prev/next)
- Monthly stats: total classes, total paid, balance due
- Per-subject dues breakdown (monthly fee, total classes, attended, absent, deduction, net dues)
- Calendar grid with attended dates highlighted (hover to see subject)
- Payment form (amount, date, note)
- Payment history for the month

Not found: 303 redirect to `/`.

---

## Attendance Routes

### GET /attendance
**Daily attendance page.**

| Param | Type | Default | Notes |
|-------|------|---------|-------|
| d | string (ISO date) | today | Date to view/edit |
| message | string | "" | Flash message |
| error | string | "" | Flash error |

Response: HTML page with all active students listed. Under each student, checkboxes for their enrolled subjects. Already-attended subject pairs for the date are pre-checked.

### POST /attendance
**Save attendance for a date.**

| Form Field | Type | Notes |
|------------|------|-------|
| d | string (ISO date) | Target date |
| att_{student_id}_{subject_id} | string | One field per checked student-subject pair |

Behaviour: Deletes all existing attendance for active students on that date, then creates new records for checked student-subject pairs. This allows both marking and unmarking attendance.

Success: 303 redirect to `/attendance?d={date}` with success message.
Invalid date: 303 redirect to `/attendance`.

---

## Payment Routes

### POST /students/{student_id}/payments
**Record a payment.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| amount | string | yes | Must parse to Decimal > 0 |
| payment_date | string | yes | ISO date format |
| note | string | no | Trimmed; blank → NULL |
| month | int | yes | For redirect context |
| year | int | yes | For redirect context |

Success: 303 redirect to student detail with success message.
Validation error: 303 redirect to student detail with error.
Student not found: 303 redirect to `/`.

### POST /payments/{payment_id}/delete
**Delete a payment.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| student_id | int | yes | For redirect |
| month | int | yes | For redirect |
| year | int | yes | For redirect |

Success: 303 redirect to student detail with success message.
Not found: Graceful — still redirects without error.

---

## Summary Route

### GET /summary
**Monthly summary of all active students.**

| Param | Type | Default | Notes |
|-------|------|---------|-------|
| month | int | current month | 1–12 |
| year | int | current year | |

Response: HTML page showing:
- Month navigation
- Grand totals: total dues, total paid, overall balance
- Per-student table: name, classes attended, monthly fee, deductions, net dues, paid, balance

---

## Common Patterns

- **Flash messages**: Passed via query string parameters `message` and `error`. Displayed in the base template.
- **Redirects**: All POST routes return 303 (See Other) redirects to prevent form re-submission.
- **Validation**: Server-side only. Invalid input redirects back to the form with an error message.
- **No authentication**: All routes are public (single-user app).
