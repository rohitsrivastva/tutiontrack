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
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Attendance, Payment, Student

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
    query = db.query(Student)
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
def student_add_form(request: Request):
    return templates.TemplateResponse(
        "student_form.html",
        {"request": request, "student": None, "message": "", "error": ""},
    )


@app.post("/students/add")
def student_add(
    name: str = Form(...),
    fee_per_session: str = Form(...),
    db: Session = Depends(get_db),
):
    name = name.strip()
    if not name:
        return RedirectResponse(url="/students/add?error=Name+is+required", status_code=303)
    try:
        fee = Decimal(fee_per_session)
        if fee <= 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        return RedirectResponse(url="/students/add?error=Invalid+fee+amount", status_code=303)
    student = Student(name=name, fee_per_session=fee)
    db.add(student)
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
    return templates.TemplateResponse(
        "student_form.html",
        {"request": request, "student": student, "message": message, "error": error},
    )


@app.post("/students/{student_id}/edit")
def student_edit(
    student_id: int,
    name: str = Form(...),
    fee_per_session: str = Form(...),
    is_active: bool = Form(False),
    db: Session = Depends(get_db),
):
    student = db.get(Student, student_id)
    if not student:
        return _redirect("/", message="Student+not+found")
    name = name.strip()
    if not name:
        return RedirectResponse(
            url=f"/students/{student_id}/edit?error=Name+is+required", status_code=303
        )
    try:
        fee = Decimal(fee_per_session)
        if fee <= 0:
            raise ValueError
    except (InvalidOperation, ValueError):
        return RedirectResponse(
            url=f"/students/{student_id}/edit?error=Invalid+fee+amount", status_code=303
        )
    student.name = name
    student.fee_per_session = fee
    student.is_active = is_active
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
    classes_count = len(attended_dates)
    dues = classes_count * student.fee_per_session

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
    balance = dues - total_paid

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
            "classes_count": classes_count,
            "dues": dues,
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

    students = (
        db.query(Student).filter(Student.is_active == True).order_by(Student.name).all()
    )
    present_ids = {
        a.student_id
        for a in db.query(Attendance).filter(Attendance.date == view_date).all()
    }

    return templates.TemplateResponse(
        "attendance.html",
        {
            "request": request,
            "students": students,
            "view_date": view_date,
            "present_ids": present_ids,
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

    present_ids = set()
    for key in form_data:
        if key.startswith("student_"):
            try:
                sid = int(key.split("_")[1])
                present_ids.add(sid)
            except (ValueError, IndexError):
                pass

    # Get all active students
    active_students = db.query(Student).filter(Student.is_active == True).all()
    active_ids = {s.id for s in active_students}

    # Remove existing attendance for this date (for active students only)
    db.query(Attendance).filter(
        Attendance.date == view_date,
        Attendance.student_id.in_(active_ids),
    ).delete(synchronize_session=False)

    # Add attendance for checked students
    for sid in present_ids:
        if sid in active_ids:
            db.add(Attendance(student_id=sid, date=view_date))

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

    students = db.query(Student).filter(Student.is_active == True).order_by(Student.name).all()

    summary_data = []
    grand_dues = Decimal("0")
    grand_paid = Decimal("0")

    for student in students:
        classes_count = (
            db.query(func.count(Attendance.id))
            .filter(
                Attendance.student_id == student.id,
                extract("year", Attendance.date) == view_year,
                extract("month", Attendance.date) == view_month,
            )
            .scalar()
        )
        dues = classes_count * student.fee_per_session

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

        summary_data.append(
            {
                "student": student,
                "classes": classes_count,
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
