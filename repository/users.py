from fastapi import HTTPException
from sqlalchemy.orm import Session
from starlette import status

from models.users import User


def get_user_by_email(email: str, db: Session):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"User with email = {email} not found")
    return user
