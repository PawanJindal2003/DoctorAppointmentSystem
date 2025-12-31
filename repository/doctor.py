from datetime import date, timedelta, datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

import enums
from models import availability, appointments
from models.users import User
from scheme.doctor import DoctorAvailabilitySchema, AppointmentOut

SLOT_DURATION_MINUTES = 30


def set_availability(
        request: DoctorAvailabilitySchema,
        doctor_id,
        doctor_role,
        db: Session
):
    if doctor_role != enums.UserRole.DOCTOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only doctors can set availability"
        )

    new_availability = availability.DoctorAvailability(
        doctor_id=doctor_id,
        date=request.availability_date,
        start_time=request.start_time,
        end_time=request.end_time
    )

    db.add(new_availability)
    db.commit()
    db.refresh(new_availability)

    return {"message": "Availability set successfully"}


def check_appointments(
        doctor_id: int,
        doctor_role: str,
        days: int,
        db: Session
):
    if doctor_role != enums.UserRole.DOCTOR:
        raise HTTPException(
            status_code=403,
            detail="Only doctors can view appointments"
        )

    start_date = date.today()
    end_date = start_date + timedelta(days=days)

    appointments_list = db.query(
        appointments.Appointment,
        User.name.label("patient_name")
    ).join(
        User, User.id == appointments.Appointment.patient_id
    ).filter(
        appointments.Appointment.doctor_id == doctor_id,
        appointments.Appointment.appointment_date >= start_date,
        appointments.Appointment.appointment_date <= end_date
    ).all()

    result = []
    for appt, patient_name in appointments_list:
        start_time = appt.appointment_time
        end_time = (datetime.combine(date.today(), start_time) + timedelta(minutes=SLOT_DURATION_MINUTES)).time()

        result.append(AppointmentOut(
            patient_id=appt.patient_id,
            patient_name=patient_name,
            appointment_date=appt.appointment_date,
            appointment_start_time=start_time,
            appointment_end_time=end_time
        ))

    return result
