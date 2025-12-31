from datetime import date, time
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.users import User
from oauth.oauth2 import get_current_user
from repository import patient as patients_repo
from scheme.patient import DoctorOut, DoctorAvailabilityOut, AppointmentOut

router = APIRouter(
    prefix="/patient",
    tags=["Patient APIs"]
)


@router.get("/doctors", response_model=List[DoctorOut])
def get_all_doctors(
        current_patient: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    doctors = patients_repo.get_doctors(current_patient.role, db=db)
    return doctors


@router.get("/doctors/{doctor_id}/availability", response_model=List[DoctorAvailabilityOut])
def get_doctor_availability(
        doctor_id: int,
        current_patient: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    available_slots = patients_repo.get_doctor_availability(doctor_id, current_patient.role, db=db)
    return available_slots


@router.post("/appointments", response_model=AppointmentOut)
def book_appointment(
        appointment_date: date,
        appointment_time: time,
        doctor_id: int,
        current_patient: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return patients_repo.book_appointment(
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        doctor_id=doctor_id,
        patient_id=current_patient.id,
        patient_role=current_patient.role,
        db=db
    )


@router.put("/appointment/cancel")
def cancel_appointment(
        appointment_id: int,
        current_patient: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return patients_repo.cancel_appointment(appointment_id, current_patient.id, current_patient.role, db)
