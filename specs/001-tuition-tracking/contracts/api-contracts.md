# Route Contracts: TutionTrack

TutionTrack is a **server-rendered** web application. All interactions use HTML forms and redirects — there is no JSON API. Routes return either HTML pages (`GET`) or redirect responses (`POST` → 303).

All monetary values use Python `Decimal` internally and are rendered as formatted text in templates.

---

## Student Routes

### GET /
**Home page — student list.**

| Param | Type | Default | Notes |
|-------|------|---------|-------|
| show_inactive | bool | false | Include deactivated students |
| message | string | "" | Flash success message |
| error | string | "" | Flash error message |

Response: HTML page listing all active students (sorted by name). Each student card shows name and fee per session.

### GET /students/add
**Add student form.**

Response: HTML form with name and fee_per_session inputs.

### POST /students/add
**Create a new student.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| name | string | yes | Trimmed; must be non-empty |
| fee_per_session | string | yes | Must parse to Decimal > 0 |

Success: 303 redirect to `/` with success message.
Validation error: 303 redirect to `/students/add` with error in query string.

### GET /students/{student_id}/edit
**Edit student form.**

Response: HTML form pre-filled with student data. Includes is_active checkbox.
Not found: 303 redirect to `/`.

### POST /students/{student_id}/edit
**Update an existing student.**

| Form Field | Type | Required | Notes |
|------------|------|----------|-------|
| name | string | yes | Trimmed; must be non-empty |
| fee_per_session | string | yes | Must parse to Decimal > 0 |
| is_active | bool | no | Checkbox — absent = false |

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
- Student name and fee
- Month navigation (prev/next)
- Monthly stats: classes attended, total paid, balance due
- Calendar grid with attended dates highlighted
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

Response: HTML page with all active students listed with checkboxes. Students already marked present for the date are pre-checked.

### POST /attendance
**Save attendance for a date.**

| Form Field | Type | Notes |
|------------|------|-------|
| d | string (ISO date) | Target date |
| student_{id} | string | One field per checked student |

Behaviour: Deletes all existing attendance for active students on that date, then creates new records for checked students. This allows both marking and unmarking attendance.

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
- Per-student table: name, classes attended, dues, paid, balance

---

## Common Patterns

- **Flash messages**: Passed via query string parameters `message` and `error`. Displayed in the base template.
- **Redirects**: All POST routes return 303 (See Other) redirects to prevent form re-submission.
- **Validation**: Server-side only. Invalid input redirects back to the form with an error message.
- **No authentication**: All routes are public (single-user app).
