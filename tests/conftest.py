import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import enums
from database import Base, get_db
from main import app
from models.availability import DoctorAvailability
from models.users import User
from oauth.hashing import Hash

# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database dependency override"""

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_patient(db):
    """Create a sample patient user"""
    patient = User(
        name="John Doe",
        email="patient@test.com",
        password=Hash.bcrypt("Password123!"),
        role=enums.UserRole.PATIENT,
        speciality=None
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@pytest.fixture
def sample_doctor(db):
    """Create a sample doctor user"""
    doctor = User(
        name="Dr. Smith",
        email="doctor@test.com",
        password=Hash.bcrypt("Password123!"),
        role=enums.UserRole.DOCTOR,
        speciality="Cardiology"
    )
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    return doctor


@pytest.fixture
def patient_token(client, sample_patient):
    """Get authentication token for patient"""
    response = client.post(
        "/auth/login",
        data={
            "username": "patient@test.com",
            "password": "Password123!"
        }
    )
    return response.json()["access_token"]


@pytest.fixture
def doctor_token(client, sample_doctor):
    """Get authentication token for doctor"""
    response = client.post(
        "/auth/login",
        data={
            "username": "doctor@test.com",
            "password": "Password123!"
        }
    )
    return response.json()["access_token"]


@pytest.fixture
def sample_availability(db, sample_doctor):
    """Create sample doctor availability"""
    from datetime import date, time, timedelta

    availability = DoctorAvailability(
        doctor_id=sample_doctor.id,
        date=date.today() + timedelta(days=1),
        start_time=time(9, 0),
        end_time=time(12, 0)
    )
    db.add(availability)
    db.commit()
    db.refresh(availability)
    return availability
