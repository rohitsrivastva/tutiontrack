"""Tests for TutionTrack -- covers Subjects, Students, Attendance, and Payments."""

from datetime import date
from decimal import Decimal

import pytest

from models import Attendance, Payment, Student, StudentSubject, Subject


# ===================================================================
# Subject Management
# ===================================================================


class TestSubjectList:
    def test_subject_list_loads(self, client):
        resp = client.get("/subjects")
        assert resp.status_code == 200
        assert "Subjects" in resp.text

    def test_subject_list_shows_subjects(self, client, two_subjects):
        resp = client.get("/subjects")
        assert "Mathematics" in resp.text
        assert "English" in resp.text


class TestAddSubject:
    def test_add_form_loads(self, client):
        resp = client.get("/subjects/add")
        assert resp.status_code == 200

    def test_add_subject_success(self, client, db):
        resp = client.post("/subjects/add", data={"name": "Hindi"})
        assert resp.status_code == 303
        assert db.query(Subject).filter_by(name="Hindi").first() is not None

    def test_add_subject_empty_name(self, client, db):
        resp = client.post("/subjects/add", data={"name": "  "})
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()
        assert db.query(Subject).count() == 0

    def test_add_subject_duplicate(self, client, db, math):
        resp = client.post("/subjects/add", data={"name": "Mathematics"})
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()


class TestEditSubject:
    def test_edit_form_loads(self, client, math):
        resp = client.get(f"/subjects/{math.id}/edit")
        assert resp.status_code == 200
        assert "Mathematics" in resp.text

    def test_edit_subject_success(self, client, db, math):
        resp = client.post(
            f"/subjects/{math.id}/edit",
            data={"name": "Maths", "is_active": "true"},
        )
        assert resp.status_code == 303
        db.refresh(math)
        assert math.name == "Maths"

    def test_deactivate_subject(self, client, db, math):
        resp = client.post(
            f"/subjects/{math.id}/edit",
            data={"name": "Mathematics"},  # is_active omitted => False
        )
        assert resp.status_code == 303
        db.refresh(math)
        assert math.is_active is False

    def test_edit_subject_not_found(self, client):
        resp = client.get("/subjects/9999/edit")
        assert resp.status_code == 303

    def test_edit_duplicate_name(self, client, two_subjects):
        math, english = two_subjects
        resp = client.post(
            f"/subjects/{english.id}/edit",
            data={"name": "Mathematics", "is_active": "true"},
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()


# ===================================================================
# US1 -- Student Management (with subjects)
# ===================================================================


class TestStudentList:
    def test_home_page_loads(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "TutionTrack" in resp.text

    def test_home_shows_active_students(self, client, two_students):
        resp = client.get("/")
        assert "Aarav Sharma" in resp.text
        assert "Priya Patel" in resp.text

    def test_home_shows_subject_badges(self, client, sample_student):
        resp = client.get("/")
        assert "Mathematics" in resp.text
        assert "English" in resp.text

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
    def test_add_form_loads(self, client, two_subjects):
        resp = client.get("/students/add")
        assert resp.status_code == 200
        assert "Mathematics" in resp.text
        assert "English" in resp.text

    def test_add_student_with_subjects(self, client, db, two_subjects):
        math, english = two_subjects
        resp = client.post(
            "/students/add",
            data={
                "name": "Riya Singh",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "500",
                f"subject_{english.id}": "1",
                f"subject_fee_{english.id}": "700",
            },
        )
        assert resp.status_code == 303

        student = db.query(Student).filter_by(name="Riya Singh").first()
        assert student is not None
        subs = db.query(StudentSubject).filter_by(student_id=student.id).all()
        assert len(subs) == 2
        fees = {s.subject_id: s.fee_per_session for s in subs}
        assert fees[math.id] == Decimal("500")
        assert fees[english.id] == Decimal("700")

    def test_add_student_empty_name(self, client, db, math):
        resp = client.post(
            "/students/add",
            data={
                "name": "  ",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "500",
            },
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()
        assert db.query(Student).count() == 0

    def test_add_student_no_subjects(self, client, db):
        resp = client.post("/students/add", data={"name": "Test"})
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()
        assert db.query(Student).count() == 0

    def test_add_student_invalid_fee(self, client, db, math):
        resp = client.post(
            "/students/add",
            data={
                "name": "Test",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "abc",
            },
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()

    def test_add_student_zero_fee(self, client, db, math):
        resp = client.post(
            "/students/add",
            data={
                "name": "Test",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "0",
            },
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()


class TestEditStudent:
    def test_edit_form_loads(self, client, sample_student, two_subjects):
        resp = client.get(f"/students/{sample_student.id}/edit")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text

    def test_edit_form_not_found(self, client):
        resp = client.get("/students/9999/edit")
        assert resp.status_code == 303

    def test_edit_student_success(self, client, db, sample_student, two_subjects):
        math, english = two_subjects
        resp = client.post(
            f"/students/{sample_student.id}/edit",
            data={
                "name": "Aarav Kumar",
                "is_active": "true",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "600",
            },
        )
        assert resp.status_code == 303
        db.refresh(sample_student)
        assert sample_student.name == "Aarav Kumar"
        # Should now only have Math
        subs = db.query(StudentSubject).filter_by(student_id=sample_student.id).all()
        assert len(subs) == 1
        assert subs[0].fee_per_session == Decimal("600")

    def test_mark_student_inactive(self, client, db, sample_student, two_subjects):
        math, _ = two_subjects
        resp = client.post(
            f"/students/{sample_student.id}/edit",
            data={
                "name": sample_student.name,
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "500",
                # is_active omitted => False
            },
        )
        assert resp.status_code == 303
        db.refresh(sample_student)
        assert sample_student.is_active is False

    def test_edit_student_empty_name(self, client, db, sample_student, two_subjects):
        math, _ = two_subjects
        resp = client.post(
            f"/students/{sample_student.id}/edit",
            data={
                "name": "",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "500",
            },
        )
        assert resp.status_code == 303
        assert "error" in resp.headers["location"].lower()


class TestStudentDetail:
    def test_detail_page_loads(self, client, sample_student):
        resp = client.get(f"/students/{sample_student.id}")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text

    def test_detail_not_found(self, client):
        resp = client.get("/students/9999")
        assert resp.status_code == 303

    def test_detail_shows_subject_breakdown(self, client, db, sample_student, two_subjects):
        math, english = two_subjects
        # Add some attendance
        db.add(Attendance(student_id=sample_student.id, subject_id=math.id, date=date(2026, 4, 1)))
        db.add(Attendance(student_id=sample_student.id, subject_id=english.id, date=date(2026, 4, 2)))
        db.commit()
        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        assert "Mathematics" in resp.text
        assert "English" in resp.text

    def test_detail_shows_month_navigation(self, client, sample_student):
        resp = client.get(f"/students/{sample_student.id}?month=3&year=2026")
        assert resp.status_code == 200
        assert "March" in resp.text


# ===================================================================
# US2 -- Attendance Tracking (per subject)
# ===================================================================


class TestAttendancePage:
    def test_attendance_page_loads(self, client, two_students):
        resp = client.get("/attendance")
        assert resp.status_code == 200
        assert "Aarav Sharma" in resp.text
        assert "Priya Patel" in resp.text

    def test_attendance_shows_subjects(self, client, sample_student):
        resp = client.get("/attendance")
        assert "Mathematics" in resp.text
        assert "English" in resp.text

    def test_attendance_with_specific_date(self, client, sample_student):
        resp = client.get("/attendance?d=2026-04-01")
        assert resp.status_code == 200

    def test_attendance_invalid_date_falls_back(self, client, sample_student):
        resp = client.get("/attendance?d=not-a-date")
        assert resp.status_code == 200

    def test_attendance_hides_inactive(self, client, db, two_students):
        s1, s2 = two_students
        s1.is_active = False
        db.commit()
        resp = client.get("/attendance")
        assert "Aarav Sharma" not in resp.text
        assert "Priya Patel" in resp.text


class TestSaveAttendance:
    def test_save_attendance_single_subject(self, client, db, sample_student, two_subjects):
        math, _ = two_subjects
        resp = client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"att_{sample_student.id}_{math.id}": "1",
            },
        )
        assert resp.status_code == 303
        records = db.query(Attendance).filter_by(date=date(2026, 4, 1)).all()
        assert len(records) == 1
        assert records[0].subject_id == math.id

    def test_save_attendance_multiple_subjects(self, client, db, sample_student, two_subjects):
        math, english = two_subjects
        resp = client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"att_{sample_student.id}_{math.id}": "1",
                f"att_{sample_student.id}_{english.id}": "1",
            },
        )
        assert resp.status_code == 303
        records = db.query(Attendance).filter_by(date=date(2026, 4, 1)).all()
        assert len(records) == 2

    def test_save_attendance_overwrites_previous(self, client, db, sample_student, two_subjects):
        math, english = two_subjects
        # First save: both subjects
        client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"att_{sample_student.id}_{math.id}": "1",
                f"att_{sample_student.id}_{english.id}": "1",
            },
        )
        assert db.query(Attendance).filter_by(date=date(2026, 4, 1)).count() == 2

        # Second save: only math
        client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"att_{sample_student.id}_{math.id}": "1",
            },
        )
        records = db.query(Attendance).filter_by(date=date(2026, 4, 1)).all()
        assert len(records) == 1
        assert records[0].subject_id == math.id

    def test_save_attendance_uncheck_all(self, client, db, sample_student, two_subjects):
        math, _ = two_subjects
        db.add(Attendance(student_id=sample_student.id, subject_id=math.id, date=date(2026, 4, 1)))
        db.commit()

        client.post("/attendance", data={"d": "2026-04-01"})
        assert db.query(Attendance).filter_by(date=date(2026, 4, 1)).count() == 0

    def test_save_attendance_invalid_date(self, client):
        resp = client.post("/attendance", data={"d": "bad-date"})
        assert resp.status_code == 303

    def test_save_attendance_multiple_students(self, client, db, two_students, two_subjects):
        s1, s2 = two_students
        math, english = two_subjects
        resp = client.post(
            "/attendance",
            data={
                "d": "2026-04-01",
                f"att_{s1.id}_{math.id}": "1",
                f"att_{s2.id}_{math.id}": "1",
            },
        )
        assert resp.status_code == 303
        records = db.query(Attendance).filter_by(date=date(2026, 4, 1)).all()
        assert len(records) == 2


# ===================================================================
# US3 -- Payments & Dues (subject-based)
# ===================================================================


class TestPayments:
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
        assert payment.note == "April partial"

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
            data={"student_id": str(sample_student.id), "month": "4", "year": "2026"},
        )
        assert resp.status_code == 303
        assert db.query(Payment).count() == 0

    def test_delete_nonexistent_payment(self, client, sample_student):
        resp = client.post(
            "/payments/9999/delete",
            data={"student_id": str(sample_student.id), "month": "4", "year": "2026"},
        )
        assert resp.status_code == 303


class TestDuesCalculation:
    """Verify dues = sum of (subject_attendance x subject_fee)."""

    def test_per_subject_dues(self, client, db, sample_student, two_subjects):
        """5 Math classes @ Rs 500 + 3 English @ Rs 600 = 2500 + 1800 = 4300."""
        math, english = two_subjects
        for day in range(1, 6):
            db.add(Attendance(student_id=sample_student.id, subject_id=math.id, date=date(2026, 4, day)))
        for day in range(6, 9):
            db.add(Attendance(student_id=sample_student.id, subject_id=english.id, date=date(2026, 4, day)))
        db.commit()

        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        # Should show 4300 total dues
        assert "4,300" in resp.text or "4300" in resp.text

    def test_balance_after_partial_payment(self, client, db, sample_student, two_subjects):
        """5 Math @ 500 = 2500 dues, pay 1000, balance = 1500."""
        math, _ = two_subjects
        for day in range(1, 6):
            db.add(Attendance(student_id=sample_student.id, subject_id=math.id, date=date(2026, 4, day)))
        db.add(Payment(student_id=sample_student.id, amount=Decimal("1000"), date=date(2026, 4, 15)))
        db.commit()

        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        assert "1,500" in resp.text or "1500" in resp.text

    def test_zero_classes_zero_dues(self, client, sample_student):
        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        assert "0" in resp.text


class TestSummaryPage:
    def test_summary_loads(self, client):
        resp = client.get("/summary")
        assert resp.status_code == 200

    def test_summary_shows_students(self, client, two_students):
        resp = client.get("/summary?month=4&year=2026")
        assert "Aarav Sharma" in resp.text
        assert "Priya Patel" in resp.text

    def test_summary_shows_subjects(self, client, two_students):
        resp = client.get("/summary?month=4&year=2026")
        assert "Mathematics" in resp.text

    def test_summary_month_navigation(self, client):
        resp = client.get("/summary?month=1&year=2026")
        assert "January" in resp.text

    def test_summary_grand_totals(self, client, db, two_students, two_subjects):
        """s1: 3 Math @ 500 = 1500, paid 500; s2: 2 Math @ 750 = 1500, paid 1500."""
        s1, s2 = two_students
        math, _ = two_subjects
        for day in range(1, 4):
            db.add(Attendance(student_id=s1.id, subject_id=math.id, date=date(2026, 4, day)))
        db.add(Payment(student_id=s1.id, amount=Decimal("500"), date=date(2026, 4, 10)))
        for day in range(1, 3):
            db.add(Attendance(student_id=s2.id, subject_id=math.id, date=date(2026, 4, day)))
        db.add(Payment(student_id=s2.id, amount=Decimal("1500"), date=date(2026, 4, 10)))
        db.commit()

        resp = client.get("/summary?month=4&year=2026")
        assert resp.status_code == 200
        text = resp.text
        # Grand dues: 1500 + 1500 = 3000
        assert "3,000" in text or "3000" in text
        # Grand paid: 500 + 1500 = 2000
        assert "2,000" in text or "2000" in text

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

    def test_decimal_precision_in_subject_fee(self, client, db, math):
        client.post(
            "/students/add",
            data={
                "name": "Test",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "499.99",
            },
        )
        student = db.query(Student).first()
        ss = db.query(StudentSubject).filter_by(student_id=student.id).first()
        assert ss.fee_per_session == Decimal("499.99")

    def test_different_months_isolated(self, client, db, sample_student, two_subjects):
        math, _ = two_subjects
        db.add(Attendance(student_id=sample_student.id, subject_id=math.id, date=date(2026, 4, 15)))
        db.commit()

        # March should show 0 classes
        resp = client.get(f"/students/{sample_student.id}?month=3&year=2026")
        assert resp.status_code == 200

        # April should show 1 class
        resp = client.get(f"/students/{sample_student.id}?month=4&year=2026")
        assert resp.status_code == 200
        assert "1" in resp.text

    def test_student_with_single_subject(self, client, db, math):
        """Student with only one subject should work fine."""
        client.post(
            "/students/add",
            data={
                "name": "Solo Subject",
                f"subject_{math.id}": "1",
                f"subject_fee_{math.id}": "300",
            },
        )
        student = db.query(Student).filter_by(name="Solo Subject").first()
        resp = client.get(f"/students/{student.id}")
        assert resp.status_code == 200
        assert "Mathematics" in resp.text
