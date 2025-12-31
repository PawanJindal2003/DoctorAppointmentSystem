from datetime import date, time

from pydantic import BaseModel, field_validator, Field


class DoctorAvailabilitySchema(BaseModel):
    availability_date: date = Field(..., description="Availability date")
    start_time: time = Field(..., description="Start time of availability")
    end_time: time = Field(..., description="End time of availability")

    @field_validator("availability_date")
    @classmethod
    def validate_date(cls, v):
        from datetime import date as dt_date
        if v < dt_date.today():
            raise ValueError("Availability date cannot be in the past")
        return v

    @field_validator("end_time")
    @classmethod
    def validate_time_range(cls, v, info):
        start_time = info.data.get("start_time")
        if start_time and v <= start_time:
            raise ValueError("End time must be after start time")
        return v

    class Config:
        json_encoders = {
            date: lambda v: v.isoformat(),
            time: lambda v: v.strftime("%H:%M")
        }
        from_attributes = True


class AppointmentOut(BaseModel):
    patient_id: int
    patient_name: str = Field(..., min_length=1, max_length=100)
    appointment_date: date
    appointment_start_time: time
    appointment_end_time: time

    class Config:
        from_attributes = True
        json_encoders = {
            date: lambda v: v.isoformat(),
            time: lambda v: v.strftime("%H:%M")
        }
