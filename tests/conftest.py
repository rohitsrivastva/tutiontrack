"""Shared fixtures for TutionTrack tests."""

import pytest
from sqlalchemy import create_engine, StaticPool
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from models import Attendance, Payment, Student, StudentSubject, Subject

# In-memory SQLite for tests -- fast and isolated.
# StaticPool ensures every connection shares the same in-memory database.
TEST_DATABASE_URL = "sqlite://"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


@pytest.fixture(autouse=True)
def setup_database():
    """Create all tables before each test and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db():
    """Provide a database session scoped to a single test."""
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db):
    """FastAPI TestClient wired to the test database."""
    from fastapi.testclient import TestClient
    from app import app

    def _override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app, follow_redirects=False) as c:
        yield c
    app.dependency_overrides.clear()


# ----- Subject fixtures -----

@pytest.fixture()
def math(db) -> Subject:
    s = Subject(name="Mathematics")
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@pytest.fixture()
def english(db) -> Subject:
    s = Subject(name="English")
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@pytest.fixture()
def two_subjects(db) -> tuple[Subject, Subject]:
    s1 = Subject(name="Mathematics")
    s2 = Subject(name="English")
    db.add_all([s1, s2])
    db.commit()
    db.refresh(s1)
    db.refresh(s2)
    return s1, s2


# ----- Student fixtures (with subjects) -----

@pytest.fixture()
def sample_student(db, two_subjects) -> Student:
    """Create a student enrolled in Math (Rs 500) and English (Rs 600)."""
    math_subj, eng_subj = two_subjects
    student = Student(name="Aarav Sharma")
    db.add(student)
    db.flush()
    db.add(StudentSubject(student_id=student.id, subject_id=math_subj.id, fee_per_session=500))
    db.add(StudentSubject(student_id=student.id, subject_id=eng_subj.id, fee_per_session=600))
    db.commit()
    db.refresh(student)
    return student


@pytest.fixture()
def two_students(db, two_subjects) -> tuple[Student, Student]:
    """Create two students, both enrolled in Math and English."""
    math_subj, eng_subj = two_subjects
    s1 = Student(name="Aarav Sharma")
    s2 = Student(name="Priya Patel")
    db.add_all([s1, s2])
    db.flush()
    db.add(StudentSubject(student_id=s1.id, subject_id=math_subj.id, fee_per_session=500))
    db.add(StudentSubject(student_id=s1.id, subject_id=eng_subj.id, fee_per_session=600))
    db.add(StudentSubject(student_id=s2.id, subject_id=math_subj.id, fee_per_session=750))
    db.commit()
    db.refresh(s1)
    db.refresh(s2)
    return s1, s2
