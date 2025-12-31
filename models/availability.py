import datetime

from sqlalchemy import Date, Time, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class DoctorAvailability(Base):
    __tablename__ = "availability"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    doctor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    date: Mapped[datetime.date] = mapped_column(Date)
    start_time: Mapped[datetime.time] = mapped_column(Time)
    end_time: Mapped[datetime.time] = mapped_column(Time)


class Config:
    orm_mode = True
