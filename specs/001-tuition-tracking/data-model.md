# Data Model: TutionTrack

Five tables in a SQLite database. Uses SQLAlchemy 2.x ORM with `Numeric(10,2)` (Python `Decimal`) for all monetary fields to prevent floating-point errors.

## Entity: Subject

Represents a subject that can be taught (shared across all students).

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| name | String(255) | UNIQUE, NOT NULL | e.g. "Mathematics", "English" |
| is_active | Boolean | NOT NULL, default=true | Hide from forms when deactivated |
| created_at | DateTime | NOT NULL, server default now() | |

**Relationships**:
- `student_subjects` -> StudentSubject (one-to-many, cascade delete)
- `attendances` -> Attendance (one-to-many, cascade delete)

## Entity: Student

Represents a tuition student managed by the user.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| name | String(255) | NOT NULL | Full name of the student |
| is_active | Boolean | NOT NULL, default=true | Soft-delete flag |
| created_at | DateTime | NOT NULL, server default now() | |

**Relationships**:
- `student_subjects` -> StudentSubject (one-to-many, cascade delete)
- `attendances` -> Attendance (one-to-many, cascade delete)
- `payments` -> Payment (one-to-many, cascade delete)

## Entity: StudentSubject

Links a student to a subject with a monthly fee. Each student can have one or more subjects, and each subject can have a different rate.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| student_id | Integer | FK->students.id, NOT NULL | |
| subject_id | Integer | FK->subjects.id, NOT NULL | |
| monthly_fee | Numeric(10,2) | NOT NULL | Monthly rate for this subject |

**Constraints**:
- `UniqueConstraint("student_id", "subject_id")` -- a student can enrol in a subject only once.

## Entity: Attendance

Records that a student attended a specific subject on a specific date.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| student_id | Integer | FK->students.id, NOT NULL | |
| subject_id | Integer | FK->subjects.id, NOT NULL | |
| date | Date | NOT NULL | Day the student attended |

**Constraints**:
- `UniqueConstraint("student_id", "subject_id", "date")` -- prevents marking the same student present for the same subject twice on the same day. A student *can* attend multiple subjects on the same day.

## Entity: Payment

Records a monetary payment made by a student.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| student_id | Integer | FK->students.id, NOT NULL | |
| amount | Numeric(10,2) | NOT NULL, > 0 | Payment amount in Rs |
| date | Date | NOT NULL | Date payment was made |
| note | Text | nullable | Optional description |
| created_at | DateTime | NOT NULL, server default now() | |

## Relationships

```
Subject  1──* StudentSubject
Subject  1──* Attendance
Student  1──* StudentSubject  (cascade delete-orphan)
Student  1──* Attendance      (cascade delete-orphan)
Student  1──* Payment         (cascade delete-orphan)
```

## Computed Values (Application Layer)

| Value | Formula | Context |
|-------|---------|---------|
| Total Class Days | `count(distinct dates with any attendance for subject in month)` | Student detail |
| Absent Days | `Total Class Days - student's attended days for subject` | Student detail |
| Per-Day Rate | `monthly_fee / Total Class Days` | Student detail |
| Deduction | `Absent Days x Per-Day Rate` | Student detail |
| Subject Net Dues | `monthly_fee - Deduction` | Student detail |
| Total Monthly Dues | `sum(Subject Net Dues for all enrolled subjects)` | Student detail, summary |
| Monthly Paid | `sum(payment.amount in month)` | Student detail, summary |
| Balance | `Total Monthly Dues - Monthly Paid` | Student detail, summary |

## Design Decisions

- **Separate Subject table** -- subjects are shared across students, enabling consistent naming.
- **StudentSubject with monthly fee** -- allows different monthly rates per subject per student (e.g. Maths Rs 500/mo for Aarav but Rs 600/mo for Priya).
- **Attendance includes subject_id** -- tracks *which* subject was attended, not just "present".
- **Decimal/Numeric** for money -- avoids floating-point rounding errors.
- **Unique constraints** at database level -- guarantees no duplicate enrolments or attendance.
- **Cascade delete** -- removing a student cleans up all related data automatically.
