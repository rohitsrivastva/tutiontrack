import calendar
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import uvicorn
from fastapi import Depends, FastAPI, Form, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import extract, func
from sqlalchemy.orm import Session, joinedload

from database import Base, engine, get_db
from models import Attendance, Payment, Student, StudentSubject, Subject

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

Base.metadata.create_all(bind=engine)

app = FastAPI(title="TutionTrack")
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _redirect(url: str, message: str = "") -> RedirectResponse:
    sep = "&" if "?" in url else "?"
    if message:
        url = f"{url}{sep}message={message}"
    return RedirectResponse(url=url, status_code=303)


def _fee_map_for_student(db: Session, student_id: int) -> dict[int, Decimal]:
    """Return {subject_id: monthly_fee} for a student."""
    rows = (
        db.query(StudentSubject)
        .filter(StudentSubject.student_id == student_id)
        .all()
    )
    return {r.subject_id: r.monthly_fee for r in rows}


def _total_class_days(db: Session, subject_id: int, year: int, month: int) -> int:
    """Count distinct dates a subject had any attendance in a given month."""
    return (
        db.query(func.count(func.distinct(Attendance.date)))
        .filter(
            Attendance.subject_id == subject_id,
            extract("year", Attendance.date) == year,
            extract("month", Attendance.date) == month,
        )
        .scalar()
    ) or 0


# ---------------------------------------------------------------------------
# Subject routes
# ---------------------------------------------------------------------------

@app.get("/subjects", response_class=HTMLResponse)
def subject_list(
    request: Request,
    message: str = "",
    error: str = "",
    db: Session = Depends(get_db),
):
    subjects = db.query(Subject).order_by(Subject.name).all()
    return templates.TemplateResponse(
        "subjects.html",
        {"request": request, "subjects": subjects, "message": message, "error": error},
    )


@app.get("/subjects/add", response_class=HTMLResponse)
def subject_add_form(request: Request):
    return templates.TemplateResponse(
        "subject_form.html",
        {"request": request, "subject": None, "message": "", "error": ""},
    )


@app.post("/subjects/add")
def subject_add(
    name: str = Form(...),
    db: Session = Depends(get_db),
):
    name = name.strip()
    if not name:
        return RedirectResponse(url="/subjects/add?error=Name+is+required", status_code=303)
    existing = db.query(Subject).filter(Subject.name == name).first()
    if existing:
        return RedirectResponse(url="/subjects/add?error=Subject+already+exists", status_code=303)
    db.add(Subject(name=name))
    db.commit()
    return _redirect("/subjects", message=f"{name}+added")


@app.get("/subjects/{subject_id}/edit", response_class=HTMLResponse)
def subject_edit_form(
    subject_id: int,
    request: Request,
    message: str = "",
    error: str = "",
    db: Session = Depends(get_db),
):
    subject = db.get(Subject, subject_id)
    if not subject:
        return _redirect("/subjects", message="Subject+not+found")
    return templates.TemplateResponse(
        "subject_form.html",
        {"request": request, "subject": subject, "message": message, "error": error},
    )


@app.post("/subjects/{subject_id}/edit")
def subject_edit(
    subject_id: int,
    name: str = Form(...),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
):
    subject = db.get(Subject, subject_id)
    if not subject:
        return _redirect("/subjects", message="Subject+not+found")
    name = name.strip()
    if not name:
        return RedirectResponse(
            url=f"/subjects/{subject_id}/edit?error=Name+is+required", status_code=303
        )
    dup = db.query(Subject).filter(Subject.name == name, Subject.id != subject_id).first()
    if dup:
        return RedirectResponse(
            url=f"/subjects/{subject_id}/edit?error=Subject+name+already+exists", status_code=303
        )
    subject.name = name
    subject.is_active = is_active
    db.commit()
    return _redirect("/subjects", message=f"{name}+updated")


# ---------------------------------------------------------------------------
# Student routes
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
def student_list(
    request: Request,
    message: str = "",
    error: str = "",
    show_inactive: bool = False,
    db: Session = Depends(get_db),
):
    query = db.query(Student).options(
        joinedload(Student.student_subjects).joinedload(StudentSubject.subject)
    )
    if not show_inactive:
        query = query.filter(Student.is_active == True)
    students = query.order_by(Student.name).all()
    return templates.TemplateResponse(
        "students.html",
        {
            "request": request,
            "students": students,
            "show_inactive": show_inactive,
            "message": message,
            "error": error,
        },
    )


@app.get("/students/add", response_class=HTMLResponse)
def student_add_form(
    request: Request,
    error: str = "",
    db: Session = Depends(get_db),
):
    subjects = db.query(Subject).filter(Subject.is_active == True).order_by(Subject.name).all()
    return templates.TemplateResponse(
        "student_form.html",
        {
            "request": request,
            "student": None,
            "subjects": subjects,
            "enrolled": {},
            "message": "",
            "error": error,
        },
    )


@app.post("/students/add")
async def student_add(
    request: Request,
    db: Session = Depends(get_db),
):
    form_data = await request.form()
    name = (form_data.get("name") or "").strip()
    if not name:
        return RedirectResponse(url="/students/add?error=Name+is+required", status_code=303)

    # Parse subject selections
    subject_fees: list[tuple[int, Decimal]] = []
    for key in form_data:
        if key.startswith("subject_") and not key.startswith("subject_fee_"):
            try:
                sid = int(key.split("_")[1])
                fee_str = form_data.get(f"subject_fee_{sid}", "")
                fee = Decimal(fee_str)
                if fee <= 0:
                    raise ValueError
                subject_fees.append((sid, fee))
            except (ValueError, IndexError, InvalidOperation):
                pass

    if not subject_fees:
        return RedirectResponse(
            url="/students/add?error=Select+at+least+one+subject+with+a+valid+fee",
            status_code=303,
        )

    student = Student(name=name)
    db.add(student)
    db.flush()

    for sid, fee in subject_fees:
        db.add(StudentSubject(student_id=student.id, subject_id=sid, monthly_fee=fee))

    db.commit()
    return _redirect("/", message=f"{name}+added+successfully")


@app.get("/students/{student_id}/edit", response_class=HTMLResponse)
def student_edit_form(
    student_id: int,
    request: Request,
    message: str = "",
    error: str = "",
    db: Session = Depends(get_db),
):
    student = db.get(Student, student_id)
    if not student:
        return _redirect("/", message="Student+not+found")

    subjects = db.query(Subject).filter(Subject.is_active == True).order_by(Subject.name).all()
    enrolled = _fee_map_for_student(db, student_id)

    return templates.TemplateResponse(
        "student_form.html",
        {
            "request": request,
            "student": student,
            "subjects": subjects,
            "enrolled": enrolled,
            "message": message,
            "error": error,
        },
    )


@app.post("/students/{student_id}/edit")
async def student_edit(
    student_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    student = db.get(Student, student_id)
    if not student:
        return _redirect("/", message="Student+not+found")

    form_data = await request.form()
    name = (form_data.get("name") or "").strip()
    if not name:
        return RedirectResponse(
            url=f"/students/{student_id}/edit?error=Name+is+required", status_code=303
        )

    is_active = form_data.get("is_active") == "true"

    # Parse subject selections
    subject_fees: list[tuple[int, Decimal]] = []
    for key in form_data:
        if key.startswith("subject_") and not key.startswith("subject_fee_"):
            try:
                sid = int(key.split("_")[1])
                fee_str = form_data.get(f"subject_fee_{sid}", "")
                fee = Decimal(fee_str)
                if fee <= 0:
                    raise ValueError
                subject_fees.append((sid, fee))
            except (ValueError, IndexError, InvalidOperation):
                pass

    if not subject_fees:
        return RedirectResponse(
            url=f"/students/{student_id}/edit?error=Select+at+least+one+subject+with+a+valid+fee",
            status_code=303,
        )

    student.name = name
    student.is_active = is_active

    # Replace subject enrollments
    db.query(StudentSubject).filter(StudentSubject.student_id == student_id).delete()
    for sid, fee in subject_fees:
        db.add(StudentSubject(student_id=student_id, subject_id=sid, monthly_fee=fee))

    db.commit()
    return _redirect("/", message=f"{name}+updated")


@app.get("/students/{student_id}", response_class=HTMLResponse)
def student_detail(
    student_id: int,
    request: Request,
    month: int | None = None,
    year: int | None = None,
    message: str = "",
    error: str = "",
    db: Session = Depends(get_db),
):
    student = db.get(Student, student_id)
    if not student:
        return _redirect("/", message="Student+not+found")

    today = date.today()
    view_year = year or today.year
    view_month = month or today.month

    # Subject fee map for this student
    fee_map = _fee_map_for_student(db, student_id)

    # Attendance for this month
    month_attendances = (
        db.query(Attendance)
        .filter(
            Attendance.student_id == student_id,
            extract("year", Attendance.date) == view_year,
            extract("month", Attendance.date) == view_month,
        )
        .all()
    )
    attended_dates = {a.date for a in month_attendances}

    # Per-subject breakdown: {subject_id: count}
    subject_counts: dict[int, int] = {}
    for a in month_attendances:
        subject_counts[a.subject_id] = subject_counts.get(a.subject_id, 0) + 1

    # Calculate dues per subject (monthly fee minus deductions for absent days)
    subject_breakdowns = []
    total_dues = Decimal("0")
    total_deductions = Decimal("0")
    # Get subject names
    subject_names = {
        s.id: s.name
        for s in db.query(Subject).filter(Subject.id.in_(list(fee_map.keys()))).all()
    }
    for sid, monthly_fee in fee_map.items():
        total_classes = _total_class_days(db, sid, view_year, view_month)
        attended = subject_counts.get(sid, 0)
        absent = max(0, total_classes - attended)
        per_day_rate = (monthly_fee / Decimal(total_classes)) if total_classes > 0 else Decimal("0")
        deduction = absent * per_day_rate
        net_dues = monthly_fee - deduction
        total_dues += net_dues
        total_deductions += deduction
        subject_breakdowns.append({
            "subject_name": subject_names.get(sid, "Unknown"),
            "monthly_fee": monthly_fee,
            "total_classes": total_classes,
            "attended": attended,
            "absent": absent,
            "per_day_rate": per_day_rate,
            "deduction": deduction,
            "net_dues": net_dues,
        })
    subject_breakdowns.sort(key=lambda x: x["subject_name"])

    classes_count = len(month_attendances)

    # Payments for this month
    month_payments = (
        db.query(Payment)
        .filter(
            Payment.student_id == student_id,
            extract("year", Payment.date) == view_year,
            extract("month", Payment.date) == view_month,
        )
        .order_by(Payment.date.desc())
        .all()
    )
    total_paid = sum(p.amount for p in month_payments)
    balance = total_dues - total_paid

    # Calendar data
    cal = calendar.Calendar(firstweekday=0)
    month_days = cal.monthdayscalendar(view_year, view_month)

    # Prev / next month
    if view_month == 1:
        prev_month, prev_year = 12, view_year - 1
    else:
        prev_month, prev_year = view_month - 1, view_year
    if view_month == 12:
        next_month, next_year = 1, view_year + 1
    else:
        next_month, next_year = view_month + 1, view_year

    # Attendance details for calendar tooltip: {day: [subject_name, ...]}
    day_subjects: dict[int, list[str]] = {}
    for a in month_attendances:
        sname = subject_names.get(a.subject_id, "?")
        day_subjects.setdefault(a.date.day, []).append(sname)

    return templates.TemplateResponse(
        "student_detail.html",
        {
            "request": request,
            "student": student,
            "view_year": view_year,
            "view_month": view_month,
            "month_name": calendar.month_name[view_month],
            "month_days": month_days,
            "attended_dates": attended_dates,
            "day_subjects": day_subjects,
            "classes_count": classes_count,
            "subject_breakdowns": subject_breakdowns,
            "total_deductions": total_deductions,
            "total_dues": total_dues,
            "total_paid": total_paid,
            "balance": balance,
            "payments": month_payments,
            "prev_month": prev_month,
            "prev_year": prev_year,
            "next_month": next_month,
            "next_year": next_year,
            "today": today,
            "message": message,
            "error": error,
        },
    )


# ---------------------------------------------------------------------------
# Attendance routes
# ---------------------------------------------------------------------------

@app.get("/attendance", response_class=HTMLResponse)
def attendance_page(
    request: Request,
    d: str | None = None,
    message: str = "",
    error: str = "",
    db: Session = Depends(get_db),
):
    try:
        view_date = date.fromisoformat(d) if d else date.today()
    except ValueError:
        view_date = date.today()

    # Active students with their enrolled subjects
    students = (
        db.query(Student)
        .filter(Student.is_active == True)
        .options(
            joinedload(Student.student_subjects).joinedload(StudentSubject.subject)
        )
        .order_by(Student.name)
        .all()
    )

    # Existing attendance for this date: set of "student_id_subject_id" strings
    present_keys = {
        f"{a.student_id}_{a.subject_id}"
        for a in db.query(Attendance).filter(Attendance.date == view_date).all()
    }

    return templates.TemplateResponse(
        "attendance.html",
        {
            "request": request,
            "students": students,
            "view_date": view_date,
            "present_keys": present_keys,
            "message": message,
            "error": error,
        },
    )


@app.post("/attendance")
async def attendance_save(
    request: Request,
    db: Session = Depends(get_db),
):
    form_data = await request.form()
    d = form_data.get("d", "")

    try:
        view_date = date.fromisoformat(d)
    except ValueError:
        return _redirect("/attendance", message="Invalid+date")

    # Parse checked (student_id, subject_id) pairs from form field names like "att_3_7"
    present_pairs: set[tuple[int, int]] = set()
    for key in form_data:
        if key.startswith("att_"):
            parts = key.split("_")
            try:
                sid = int(parts[1])
                subj_id = int(parts[2])
                present_pairs.add((sid, subj_id))
            except (ValueError, IndexError):
                pass

    # Get all active students and their enrolled subjects
    active_students = db.query(Student).filter(Student.is_active == True).all()
    active_ids = {s.id for s in active_students}

    # Get all student-subject combos for active students
    all_combos = (
        db.query(StudentSubject)
        .filter(StudentSubject.student_id.in_(active_ids))
        .all()
    )
    valid_combos = {(ss.student_id, ss.subject_id) for ss in all_combos}

    # Remove existing attendance for this date for all active student-subject combos
    db.query(Attendance).filter(
        Attendance.date == view_date,
        Attendance.student_id.in_(active_ids),
    ).delete(synchronize_session=False)

    # Add attendance for checked combos
    for sid, subj_id in present_pairs:
        if (sid, subj_id) in valid_combos:
            db.add(Attendance(student_id=sid, subject_id=subj_id, date=view_date))

    db.commit()
    return _redirect(f"/attendance?d={view_date.isoformat()}", message="Attendance+saved")


# ---------------------------------------------------------------------------
# Payment routes
# ---------------------------------------------------------------------------

@app.post("/students/{student_id}/payments")
def payment_add(
    student_id: int,
    amount: str = Form(...),
    payment_date: str = Form(...),
    note: str = Form(""),
    month: int = Form(0),
    year: int = Form(0),
    db: Session = Depends(get_db),
):
    student = db.get(Student, student_id)
    if not student:
        return _redirect("/", message="Student+not+found")

    try:
        amt = Decimal(amount)
        if amt <= 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        return RedirectResponse(
            url=f"/students/{student_id}?error=Invalid+payment+amount&month={month}&year={year}",
            status_code=303,
        )

    try:
        pdate = date.fromisoformat(payment_date)
    except ValueError:
        return RedirectResponse(
            url=f"/students/{student_id}?error=Invalid+date&month={month}&year={year}",
            status_code=303,
        )

    payment = Payment(
        student_id=student_id,
        amount=amt,
        date=pdate,
        note=note.strip() or None,
    )
    db.add(payment)
    db.commit()
    return _redirect(
        f"/students/{student_id}?month={month}&year={year}",
        message=f"Payment+of+Rs+{amt}+recorded",
    )


@app.post("/payments/{payment_id}/delete")
def payment_delete(
    payment_id: int,
    student_id: int = Form(...),
    month: int = Form(0),
    year: int = Form(0),
    db: Session = Depends(get_db),
):
    payment = db.get(Payment, payment_id)
    if payment:
        db.delete(payment)
        db.commit()
    return _redirect(
        f"/students/{student_id}?month={month}&year={year}",
        message="Payment+deleted",
    )


# ---------------------------------------------------------------------------
# Summary route
# ---------------------------------------------------------------------------

@app.get("/summary", response_class=HTMLResponse)
def summary_page(
    request: Request,
    month: int | None = None,
    year: int | None = None,
    db: Session = Depends(get_db),
):
    today = date.today()
    view_year = year or today.year
    view_month = month or today.month

    students = (
        db.query(Student)
        .filter(Student.is_active == True)
        .options(joinedload(Student.student_subjects))
        .order_by(Student.name)
        .all()
    )

    summary_data = []
    grand_dues = Decimal("0")
    grand_paid = Decimal("0")

    for student in students:
        fee_map = {ss.subject_id: ss.monthly_fee for ss in student.student_subjects}

        # Get attendance for this student this month
        attendances = (
            db.query(Attendance)
            .filter(
                Attendance.student_id == student.id,
                extract("year", Attendance.date) == view_year,
                extract("month", Attendance.date) == view_month,
            )
            .all()
        )
        classes_count = len(attendances)

        # Per-subject attendance counts
        subject_counts: dict[int, int] = {}
        for a in attendances:
            subject_counts[a.subject_id] = subject_counts.get(a.subject_id, 0) + 1

        # Calculate dues: monthly fee minus deductions for absent days
        total_monthly_fee = Decimal("0")
        dues = Decimal("0")
        deductions = Decimal("0")
        for sid, monthly_fee in fee_map.items():
            total_classes = _total_class_days(db, sid, view_year, view_month)
            attended = subject_counts.get(sid, 0)
            absent = max(0, total_classes - attended)
            per_day = (monthly_fee / Decimal(total_classes)) if total_classes > 0 else Decimal("0")
            ded = absent * per_day
            total_monthly_fee += monthly_fee
            deductions += ded
            dues += monthly_fee - ded

        paid = (
            db.query(func.coalesce(func.sum(Payment.amount), 0))
            .filter(
                Payment.student_id == student.id,
                extract("year", Payment.date) == view_year,
                extract("month", Payment.date) == view_month,
            )
            .scalar()
        )
        paid = Decimal(str(paid))
        balance = dues - paid

        # Collect subject names for display
        subject_names = [ss.subject.name for ss in student.student_subjects if ss.subject]

        summary_data.append(
            {
                "student": student,
                "subjects": ", ".join(sorted(subject_names)) if subject_names else "-",
                "classes": classes_count,
                "monthly_fee": total_monthly_fee,
                "deductions": deductions,
                "dues": dues,
                "paid": paid,
                "balance": balance,
            }
        )
        grand_dues += dues
        grand_paid += paid

    # Prev / next month
    if view_month == 1:
        prev_month, prev_year = 12, view_year - 1
    else:
        prev_month, prev_year = view_month - 1, view_year
    if view_month == 12:
        next_month, next_year = 1, view_year + 1
    else:
        next_month, next_year = view_month + 1, view_year

    return templates.TemplateResponse(
        "summary.html",
        {
            "request": request,
            "summary": summary_data,
            "view_year": view_year,
            "view_month": view_month,
            "month_name": calendar.month_name[view_month],
            "grand_dues": grand_dues,
            "grand_paid": grand_paid,
            "grand_balance": grand_dues - grand_paid,
            "prev_month": prev_month,
            "prev_year": prev_year,
            "next_month": next_month,
            "next_year": next_year,
            "message": "",
            "error": "",
        },
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
