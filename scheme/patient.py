from datetime import date, time

from pydantic import BaseModel, field_validator, Field, EmailStr


class AppointmentSchema(BaseModel):
    appointment_date: date = Field(..., description="Appointment date")
    start_time: time = Field(..., description="Appointment start time")
    end_time: time = Field(..., description="Appointment end time")

    @field_validator("appointment_date")
    @classmethod
    def validate_date(cls, v):
        from datetime import date as dt_date
        if v < dt_date.today():
            raise ValueError("Appointment date cannot be in the past")
        return v

    @field_validator("end_time")
    @classmethod
    def validate_time_range(cls, v, info):
        start_time = info.data.get("start_time")
        if start_time and v <= start_time:
            raise ValueError("End time must be after start time")
        if start_time:
            from datetime import datetime
            start_dt = datetime.combine(datetime.today(), start_time)
            end_dt = datetime.combine(datetime.today(), v)
            duration = (end_dt - start_dt).total_seconds() / 60
            if duration != 30:
                raise ValueError("Appointment duration must be exactly 30 minutes")
        return v

    class Config:
        json_encoders = {
            date: lambda v: v.isoformat(),
            time: lambda v: v.strftime("%H:%M")
        }
        from_attributes = True


class DoctorOut(BaseModel):
    id: int
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    speciality: str = Field(..., min_length=1, max_length=100)

    class Config:
        from_attributes = True


class DoctorAvailabilityOut(BaseModel):
    date: date
    time: time

    @field_validator("date")
    @classmethod
    def validate_date(cls, v):
        from datetime import date as dt_date
        if v < dt_date.today():
            raise ValueError("Availability date cannot be in the past")
        return v

    class Config:
        from_attributes = True
        json_encoders = {
            date: lambda v: v.isoformat(),
            time: lambda v: v.strftime("%H:%M")
        }


class AppointmentOut(BaseModel):
    appointment_id:int
    doctor_id: int
    patient_id: int
    appointment_date: date
    appointment_time: time
    message: str = Field(..., min_length=1, max_length=500)

    @field_validator("message")
    @classmethod
    def validate_message(cls, v):
        if not v.strip():
            raise ValueError("Message cannot be empty or only whitespace")
        return v.strip()

    class Config:
        from_attributes = True
        json_encoders = {
            date: lambda v: v.isoformat(),
            time: lambda v: v.strftime("%H:%M")
        }
