from fastapi import FastAPI

from database import engine
from models import users
from routers import auth, doctor, patient

app = FastAPI()

users.Base.metadata.create_all(engine)

app.include_router(auth.router)
app.include_router(doctor.router)
app.include_router(patient.router)
