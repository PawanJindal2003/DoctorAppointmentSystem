import uuid
from datetime import datetime, timedelta

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from starlette import status

from database import get_db
from models import users
from models.users import User
from oauth.hashing import Hash
from oauth.token import create_access_token
from scheme.auth import Token
from scheme.auth import UserRegister


def register(request: UserRegister, db: Session = Depends(get_db)):
    existing_user = db.query(users.User).filter(users.User.email == request.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    new_user = users.User(
        name=request.name,
        email=request.email,
        password=Hash.bcrypt(request.password),
        role=request.role,
        speciality=request.speciality
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully", "user_id": new_user.id}


def login(request: OAuth2PasswordRequestForm, db: Session = Depends(get_db)):
    user = db.query(users.User).filter(users.User.email == request.username).first()

    if not user or not Hash.verify(request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    access_token = create_access_token(data={"sub": user.email})
    return Token(
        message="Login Successful",
        access_token=access_token,
        token_type="bearer"
    )


mock_token_store = {}


def create_password_reset_token(email: str, db: Session):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    token = str(uuid.uuid4())

    mock_token_store[token] = {
        "email": email,
        "expiry": datetime.now() + timedelta(minutes=15)
    }
    return token


def reset_password(token: str, new_password: str, db: Session):
    token_data = mock_token_store.get(token)
    if not token_data or token_data["expiry"] < datetime.now():
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    user = db.query(User).filter(User.email == token_data["email"]).first()
    user.password = Hash.bcrypt(new_password)

    db.commit()

    del mock_token_store[token]
