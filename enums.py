from enum import Enum


class AppointmentStatus(str, Enum):
    PENDING = "pending"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class UserRole(str, Enum):
    DOCTOR = "doctor"
    PATIENT = "patient"
