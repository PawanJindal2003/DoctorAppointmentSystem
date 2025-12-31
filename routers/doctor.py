from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from models.users import User
from oauth.oauth2 import get_current_user
from repository import doctor as doctor_repo
from scheme.doctor import DoctorAvailabilitySchema, AppointmentOut

router = APIRouter(
    prefix="/doctor",
    tags=["Doctor APIs"]
)


@router.post("/set-availability")
def set_availability(
        request: DoctorAvailabilitySchema,
        current_doctor: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return doctor_repo.set_availability(request, current_doctor.id, current_doctor.role, db)


@router.get("/appointments", response_model=List[AppointmentOut])
def check_appointments(
        days: int = Query(1, ge=1, le=30),
        current_doctor: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    return doctor_repo.check_appointments(
        doctor_id=current_doctor.id,
        doctor_role=current_doctor.role,
        days=days,
        db=db
    )
