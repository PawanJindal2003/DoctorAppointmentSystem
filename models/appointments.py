from sqlalchemy import Enum as SQLEnum
from sqlalchemy import Time, ForeignKey, Date
from sqlalchemy.orm import Mapped, mapped_column

from database import Base
from enums import AppointmentStatus


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    patient_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    appointment_date: Mapped[str] = mapped_column(Date)
    appointment_time: Mapped[str] = mapped_column(Time)
    status: Mapped[AppointmentStatus] = mapped_column(
        SQLEnum(AppointmentStatus, native_enum=True),
        default=AppointmentStatus.PENDING,
        nullable=False
    )

    class Config:
        orm_mode = True
