# Data Model: TutionTrack

Three tables in a SQLite database. Uses SQLAlchemy 2.x ORM with `Numeric(10,2)` (Python `Decimal`) for all monetary fields to prevent floating-point errors.

## Entity: Student

Represents a tuition student managed by the user.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| name | String(255) | NOT NULL | Full name of the student |
| fee_per_session | Numeric(10,2) | NOT NULL | Per-class fee in Rs |
| is_active | Boolean | NOT NULL, default=true | Soft-delete flag |
| created_at | DateTime | NOT NULL, server default now() | |

**Relationships**:
- `attendances` → Attendance (one-to-many, cascade delete)
- `payments` → Payment (one-to-many, cascade delete)

**State Transitions**:
- `is_active`: true → false (mark inactive via edit form)
- `is_active`: false → true (reactivate via edit form)

## Entity: Attendance

Records that a student was present on a specific date.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| student_id | Integer | FK→students.id, NOT NULL | |
| date | Date | NOT NULL | Day the student attended |

**Constraints**:
- `UniqueConstraint("student_id", "date")` — prevents marking the same student present twice on the same day.

**Relationship**: `student` → Student (many-to-one)

## Entity: Payment

Records a monetary payment made by a student.

| Field | Type | Constraints | Notes |
|-------|------|-------------|-------|
| id | Integer | PK, auto-increment | |
| student_id | Integer | FK→students.id, NOT NULL | |
| amount | Numeric(10,2) | NOT NULL, > 0 | Payment amount in Rs |
| date | Date | NOT NULL | Date payment was made |
| note | Text | nullable | Optional description |
| created_at | DateTime | NOT NULL, server default now() | |

**Relationship**: `student` → Student (many-to-one)

## Relationships

```
Student 1──* Attendance  (cascade delete-orphan)
Student 1──* Payment     (cascade delete-orphan)
```

When a student is deleted, all their attendance records and payments are automatically removed.

## Computed Values (Application Layer)

These values are not stored in the database — they are calculated at query time:

| Value | Formula | Context |
|-------|---------|---------|
| Monthly Dues | `count(attendance in month) × fee_per_session` | Student detail, summary |
| Monthly Paid | `sum(payment.amount in month)` | Student detail, summary |
| Balance | `Monthly Dues − Monthly Paid` | Student detail, summary |

## Design Decisions

- **Integer PKs** over UUIDs — simpler for a small, single-user app.
- **Decimal/Numeric** for money — avoids floating-point rounding errors.
- **Unique constraint** on (student_id, date) — enforced at the database level to guarantee no duplicate attendance.
- **Cascade delete** — removing a student cleans up all related data automatically.
- **No auth tables** — single-user app, no login needed.
