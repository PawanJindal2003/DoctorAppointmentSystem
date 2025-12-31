from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db
from repository import auth as auth_repo
from scheme import auth as auth_schema

router = APIRouter(
    prefix="/auth",
    tags=["User Register and Login"]
)


@router.post("/register")
def register_user(
        request: auth_schema.UserRegister,
        db: Session = Depends(get_db)
):
    return auth_repo.register(request, db)


@router.post("/login")
def login_user(
        request: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
):
    return auth_repo.login(request, db)


@router.post("/forgot-password")
def forgot_password_request(
        request: auth_schema.ForgotPasswordRequest,
        db: Session = Depends(get_db)
):
    mock_token = auth_repo.create_password_reset_token(request.email, db)
    return {
        "message": "Password reset token generated (Mock Flow)",
        "reset_token": mock_token
    }


@router.post("/reset-password")
def reset_password_confirm(
        request: auth_schema.ResetPasswordConfirm,
        db: Session = Depends(get_db)
):
    auth_repo.reset_password(request.token, request.new_password, db)
    return {"message": "Password has been reset successfully"}
