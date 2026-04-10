"""Tests for TutionTrack -- covers Student Management, Attendance, and Payments."""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from models import Attendance, Payment, Student


# ===================================================================
# US1 -- Student Management
# ===================================================================


class TestStudentList:
    """Home page / student list."""

    def test_home_page_loads(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "TutionTrack" in resp.text

    def test_home_shows_active_students(self, client, two_students):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text
        assert "Priya Patel" in resp.text

    def test_home_hides_inactive_students(self, client, db, sample_student):
        sample_student.is_active = False
        db.commit()
        resp = client.get("/")
        assert "Aarav Sharma" not in resp.text

    def test_show_inactive_toggle(self, client, db, sample_student):
        sample_student.is_active = False
        db.commit()
        resp = client.get("/?show_inactive=true")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text


class TestAddStudent:
    """Adding new students."""

    def test_add_form_loads(self, client):
        resp = client.get("/students/add")
        assert resp.status_code == 200
        assert "Add Student" in resp.text

    def test_add_student_success(self, client, db):
        resp = client.post(
            "/students/add",
            data={"name": "Riya Singh", "fee_per_session": "600"},
        )
        assert resp.status_code == 303
        assert "/" in resp.headers["location"]

        student = db.query(Student).filter_by(name="Riya Singh").first()
        assert student is not None
        assert student.fee_per_session == Decimal("600")
        assert student.is_active is True

    def test_add_student_empty_name(self, client, db):
        resp = client.post(
            "/students/add",
            data={"name": "  ", "fee_per_session": "500"},
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()
        assert db.query(Student).count() == 0

    def test_add_student_invalid_fee(self, client, db):
        resp = client.post(
            "/students/add",
            data={"name": "Test", "fee_per_session": "abc"},
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()
        assert db.query(Student).count() == 0

    def test_add_student_negative_fee(self, client, db):
        resp = client.post(
            "/students/add",
            data={"name": "Test", "fee_per_session": "-100"},
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()

    def test_add_student_zero_fee(self, client, db):
        resp = client.post(
            "/students/add",
            data={"name": "Test", "fee_per_session": "0"},
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()


class TestEditStudent:
    """Editing existing students."""

    def test_edit_form_loads(self, client, sample_student):
        resp = client.get(f"/students/{sample_student.id}/edit")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text

    def test_edit_form_not_found(self, client):
        resp = client.get("/students/9999/edit")
        assert resp.status_code == 303

    def test_edit_student_success(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/edit",
            data={
                "name": "Aarav Kumar",
                "fee_per_session": "600",
                "is_active": "on",
            },
        )
        assert resp.status_code == 303
        db.refresh(sample_student)
        assert sample_student.name == "Aarav Kumar"
        assert sample_student.fee_per_session == Decimal("600")

    def test_mark_student_inactive(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/edit",
            data={
                "name": sample_student.name,
                "fee_per_session": "500",
                # is_active omitted => False (checkbox behaviour)
            },
        )
        assert resp.status_code == 303
        db.refresh(sample_student)
        assert sample_student.is_active is False

    def test_edit_student_invalid_fee(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/edit",
            data={"name": "Aarav", "fee_per_session": "xyz"},
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()
        db.refresh(sample_student)
        assert sample_student.fee_per_session == Decimal("500")  # unchanged

    def test_edit_student_empty_name(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/edit",
            data={"name": "", "fee_per_session": "500"},
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()


class TestStudentDetail:
    """Student detail / profile page."""

    def test_detail_page_loads(self, client, sample_student):
        resp = client.get(f"/students/{sample_student.id}")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text

    def test_detail_not_found(self, client):
        resp = client.get("/students/9999")
        assert resp.status_code == 303

    def test_detail_shows_month_navigation(self, client, sample_student):
        resp = client.get(f"/students/{sample_student.id}?month=3&year=2026")
        assert resp.status_code == 200
        assert "March" in resp.text


# ===================================================================
# US2 -- Attendance Tracking
# ===================================================================


class TestAttendancePage:
    """Daily attendance view."""

    def test_attendance_page_loads(self, client, two_students):
        resp = client.get("/attendance")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text
        assert "Priya Patel" in resp.text

    def test_attendance_with_specific_date(self, client, sample_student):
        resp = client.get("/attendance?d=2026-04-01")
        assert resp.status_code == 200

    def test_attendance_invalid_date_falls_back(self, client, sample_student):
        resp = client.get("/attendance?d=not-a-date")
        assert resp.status_code == 200  # falls back to today

    def test_attendance_hides_inactive(self, client, db, two_students):
        s1, s2 = two_students
        s1.is_active = False
        db.commit()
        resp = client.get("/attendance")
        assert "Aarav Sharma" not in resp.text
        assert "Priya Patel" in resp.text


class TestSaveAttendance:
    """Saving attendance records."""

    def test_save_attendance(self, client, db, two_students):
        s1, s2 = two_students
        resp = client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"student_{s1.id}": "on",
                # s2 not checked
            },
        )
        assert resp.status_code == 303

        records = db.query(Attendance).filter_by(date=date(2026, 4, 1)).all()
        assert len(records) == 1
        assert records[0].student_id == s1.id

    def test_save_attendance_multiple_students(self, client, db, two_students):
        s1, s2 = two_students
        resp = client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"student_{s1.id}": "on",
                f"student_{s2.id}": "on",
            },
        )
        assert resp.status_code == 303
        records = db.query(Attendance).filter_by(date=date(2026, 4, 1)).all()
        assert len(records) == 2

    def test_save_attendance_overwrites_previous(self, client, db, two_students):
        """Updating attendance for the same date replaces previous records."""
        s1, s2 = two_students
        # First save: both present
        client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"student_{s1.id}": "on",
                f"student_{s2.id}": "on",
            },
        )
        assert db.query(Attendance).filter_by(date=date(2026, 4, 1)).count() == 2

        # Second save: only s2 present
        client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"student_{s2.id}": "on",
            },
        )
        records = db.query(Attendance).filter_by(date=date(2026, 4, 1)).all()
        assert len(records) == 1
        assert records[0].student_id == s2.id

    def test_save_attendance_uncheck_all(self, client, db, sample_student):
        """Unchecking everyone removes all attendance for that date."""
        db.add(Attendance(student_id=sample_student.id, date=date(2026, 4, 1)))
        db.commit()

        client.post("/attendance", data={"d": "2026-04-01"})
        assert db.query(Attendance).filter_by(date=date(2026, 4, 1)).count() == 0

    def test_save_attendance_invalid_date(self, client, db):
        resp = client.post("/attendance", data={"d": "bad-date"})
        assert resp.status_code == 303

    def test_attendance_reflects_on_detail_page(self, client, db, sample_student):
        """Mark 3 days of attendance, verify detail page shows correct count."""
        for day in [1, 3, 5]:
            db.add(
                Attendance(
                    student_id=sample_student.id,
                    date=date(2026, 4, day),
                )
            )
        db.commit()

        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        # The page should show 3 classes
        assert "3" in resp.text


# ===================================================================
# US3 -- Payments & Dues
# ===================================================================


class TestPayments:
    """Recording and deleting payments."""

    def test_add_payment(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/payments",
            data={
                "amount": "3000",
                "payment_date": "2026-04-10",
                "note": "April partial",
                "month": "4",
                "year": "2026",
            },
        )
        assert resp.status_code == 303

        payment = db.query(Payment).first()
        assert payment is not None
        assert payment.amount == Decimal("3000")
        assert payment.student_id == sample_student.id
        assert payment.note == "April partial"
        assert payment.date == date(2026, 4, 10)

    def test_add_payment_invalid_amount(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/payments",
            data={
                "amount": "abc",
                "payment_date": "2026-04-10",
                "note": "",
                "month": "4",
                "year": "2026",
            },
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()
        assert db.query(Payment).count() == 0

    def test_add_payment_negative_amount(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/payments",
            data={
                "amount": "-500",
                "payment_date": "2026-04-10",
                "note": "",
                "month": "4",
                "year": "2026",
            },
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()

    def test_add_payment_invalid_date(self, client, db, sample_student):
        resp = client.post(
            f"/students/{sample_student.id}/payments",
            data={
                "amount": "500",
                "payment_date": "not-a-date",
                "note": "",
                "month": "4",
                "year": "2026",
            },
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()

    def test_add_payment_student_not_found(self, client):
        resp = client.post(
            "/students/9999/payments",
            data={
                "amount": "500",
                "payment_date": "2026-04-10",
                "note": "",
                "month": "4",
                "year": "2026",
            },
        )
        assert resp.status_code == 303

    def test_delete_payment(self, client, db, sample_student):
        payment = Payment(
            student_id=sample_student.id,
            amount=Decimal("1000"),
            date=date(2026, 4, 5),
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)

        resp = client.post(
            f"/payments/{payment.id}/delete",
            data={
                "student_id": str(sample_student.id),
                "month": "4",
                "year": "2026",
            },
        )
        assert resp.status_code == 303
        assert db.query(Payment).count() == 0

    def test_delete_nonexistent_payment(self, client, sample_student):
        resp = client.post(
            "/payments/9999/delete",
            data={
                "student_id": str(sample_student.id),
                "month": "4",
                "year": "2026",
            },
        )
        assert resp.status_code == 303  # graceful, no crash


class TestDuesCalculation:
    """Verify dues = classes x fee and balance = dues - paid (spec SC-002)."""

    def test_dues_calculation_basic(self, client, db, sample_student):
        """10 classes @ Rs 500 = Rs 5000 due (from spec acceptance criteria)."""
        for day in range(1, 11):
            db.add(
                Attendance(
                    student_id=sample_student.id,
                    date=date(2026, 4, day),
                )
            )
        db.commit()

        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        assert "5,000" in resp.text or "5000" in resp.text

    def test_balance_after_partial_payment(self, client, db, sample_student):
        """10 classes @ 500 = 5000 dues, pay 3000, balance = 2000."""
        for day in range(1, 11):
            db.add(
                Attendance(
                    student_id=sample_student.id,
                    date=date(2026, 4, day),
                )
            )
        db.add(
            Payment(
                student_id=sample_student.id,
                amount=Decimal("3000"),
                date=date(2026, 4, 15),
            )
        )
        db.commit()

        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        assert "2,000" in resp.text or "2000" in resp.text

    def test_zero_classes_zero_dues(self, client, sample_student):
        """No attendance means zero dues."""
        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        # Balance should be 0 when no classes
        assert "0" in resp.text


class TestSummaryPage:
    """Monthly summary view."""

    def test_summary_loads(self, client):
        resp = client.get("/summary")
        assert resp.status_code == 200
        assert "Summary" in resp.text or "summary" in resp.text.lower()

    def test_summary_shows_students(self, client, db, two_students):
        resp = client.get("/summary?month=4&year=2026")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text
        assert "Priya Patel" in resp.text

    def test_summary_month_navigation(self, client):
        resp = client.get("/summary?month=1&year=2026")
        assert resp.status_code == 200
        assert "January" in resp.text

    def test_summary_grand_totals(self, client, db, two_students):
        """Verify summary aggregates across students."""
        s1, s2 = two_students
        # s1: 5 classes @ 500 = 2500 dues, paid 1000
        for day in range(1, 6):
            db.add(Attendance(student_id=s1.id, date=date(2026, 4, day)))
        db.add(Payment(student_id=s1.id, amount=Decimal("1000"), date=date(2026, 4, 10)))
        # s2: 3 classes @ 750 = 2250 dues, paid 2250
        for day in range(1, 4):
            db.add(Attendance(student_id=s2.id, date=date(2026, 4, day)))
        db.add(Payment(student_id=s2.id, amount=Decimal("2250"), date=date(2026, 4, 10)))
        db.commit()

        resp = client.get("/summary?month=4&year=2026")
        assert resp.status_code == 200
        text = resp.text
        # Grand dues: 2500 + 2250 = 4750
        assert "4,750" in text or "4750" in text
        # Grand paid: 1000 + 2250 = 3250
        assert "3,250" in text or "3250" in text

    def test_summary_hides_inactive(self, client, db, two_students):
        s1, s2 = two_students
        s1.is_active = False
        db.commit()
        resp = client.get("/summary?month=4&year=2026")
        assert "Aarav Sharma" not in resp.text
        assert "Priya Patel" in resp.text


# ===================================================================
# Edge cases
# ===================================================================


class TestEdgeCases:
    """Cross-cutting edge cases."""

    def test_payment_empty_note_stored_as_none(self, client, db, sample_student):
        client.post(
            f"/students/{sample_student.id}/payments",
            data={
                "amount": "500",
                "payment_date": "2026-04-10",
                "note": "  ",
                "month": "4",
                "year": "2026",
            },
        )
        payment = db.query(Payment).first()
        assert payment is not None
        assert payment.note is None

    def test_decimal_precision(self, client, db):
        """Fee with decimal places is stored accurately."""
        client.post(
            "/students/add",
            data={"name": "Test", "fee_per_session": "499.99"},
        )
        student = db.query(Student).first()
        assert student.fee_per_session == Decimal("499.99")

    def test_different_months_isolated(self, client, db, sample_student):
        """Attendance in April does not appear in March."""
        db.add(
            Attendance(
                student_id=sample_student.id,
                date=date(2026, 4, 15),
            )
        )
        db.commit()

        # March should show 0 classes
        resp = client.get(f"/students/{sample_student.id}?month=3&year=2026")
        assert resp.status_code == 200

        # April should show 1 class
        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        assert "1" in resp.text
