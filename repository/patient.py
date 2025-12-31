from datetime import date, time, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session
from starlette import status

import enums
from models.appointments import Appointment
from models.availability import DoctorAvailability
from models.users import User
from scheme.patient import AppointmentOut

SLOT_DURATION_MINUTES = 30


def get_doctors(patient_role: str, db: Session):
    if patient_role != enums.UserRole.PATIENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only patients can view all doctors"
        )

    doctors_list = db.query(User).filter(User.role == enums.UserRole.DOCTOR).all()
    return doctors_list


def get_doctor_availability(doctor_id: int, patient_role: str, db: Session):
    if patient_role != enums.UserRole.PATIENT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    availabilities = db.query(DoctorAvailability).filter(
        DoctorAvailability.doctor_id == doctor_id,
        DoctorAvailability.date >= date.today()
    ).all()

    booked_appointments = db.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.status == enums.AppointmentStatus.PENDING
    ).all()

    booked_slots = set()
    for appointment in booked_appointments:
        booked_slots.add((appointment.appointment_date, appointment.appointment_time))

    available_slots = []

    for availability in availabilities:
        start_datetime = datetime.combine(availability.date, availability.start_time)
        end_datetime = datetime.combine(availability.date, availability.end_time)

        current_datetime = start_datetime
        while current_datetime < end_datetime:
            slot_time = current_datetime.time()

            if (availability.date, slot_time) not in booked_slots:
                available_slots.append({
                    "date": availability.date,
                    "time": slot_time
                })

            current_datetime += timedelta(minutes=30)

    return available_slots


def is_doctor_available(doctor_id: int, appointment_date: date, appointment_time: time, db: Session) -> bool:
    availability = db.query(DoctorAvailability).filter(
        DoctorAvailability.doctor_id == doctor_id,
        DoctorAvailability.date == appointment_date
    ).first()

    if not availability:
        return False

    start_dt = datetime.combine(appointment_date, appointment_time)
    end_dt = start_dt + timedelta(minutes=SLOT_DURATION_MINUTES)

    availability_start_dt = datetime.combine(appointment_date, availability.start_time)
    availability_end_dt = datetime.combine(appointment_date, availability.end_time)

    if start_dt < availability_start_dt or end_dt > availability_end_dt:
        return False

    existing_appointments = db.query(Appointment).filter(
        Appointment.doctor_id == doctor_id,
        Appointment.appointment_date == appointment_date
    ).all()

    for appt in existing_appointments:
        appt_start_dt = datetime.combine(appointment_date, appt.appointment_time)
        appt_end_dt = appt_start_dt + timedelta(minutes=SLOT_DURATION_MINUTES)

        if start_dt < appt_end_dt and end_dt > appt_start_dt:
            return False

    return True


def book_appointment(
        appointment_date: date,
        appointment_time: time,
        doctor_id: int,
        patient_id: int,
        patient_role: str,
        db: Session
) -> AppointmentOut:
    if patient_role != enums.UserRole.PATIENT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized")

    if not is_doctor_available(doctor_id, appointment_date, appointment_time, db):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Doctor is not available at this time")

    new_appointment = Appointment(
        doctor_id=doctor_id,
        patient_id=patient_id,
        appointment_date=appointment_date,
        appointment_time=appointment_time
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return AppointmentOut(
        appointment_id=new_appointment.id,
        doctor_id=doctor_id,
        patient_id=patient_id,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        message="Appointment booked successfully"
    )


def cancel_appointment(appointment_id: int, patient_id: int, patient_role: str, db: Session):
    if patient_role != enums.UserRole.PATIENT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only patients can cancel appointments via this endpoint"
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.patient_id == patient_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found or you do not have permission to cancel it"
        )

    if appointment.status == enums.AppointmentStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Appointment is already cancelled"
        )

    appointment.status = enums.AppointmentStatus.CANCELLED

    try:
        db.commit()
        db.refresh(appointment)
        return {"message": "Appointment cancelled successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not update appointment status"
        )
