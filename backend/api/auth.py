
import hashlib
import secrets
import os

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Response, Request
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt

from database.models import User, RefreshToken
from api.auth_dependency import get_db, get_current_user

from google.oauth2 import id_token
from google.auth.transport import requests as google_requests

from config.security import (
    SECRET_KEY,
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    REFRESH_TOKEN_EXPIRE_DAYS,
    GOOGLE_CLIENT_ID
)


router = APIRouter(prefix="/auth", tags=["Authentication"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

COOKIE_NAME = "milo_refresh_token"

COOKIE_SECURE = (
    os.getenv("COOKIE_SECURE", "false").lower() == "true"
)


# -----------------------------
# Request models
# -----------------------------

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class GoogleLoginRequest(BaseModel):
    credential: str = Field(min_length=1)


class UpdateProfileRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


# -----------------------------
# Token helpers
# -----------------------------

def create_access_token(user: User):
    expires_at = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user.id),
        "email": user.email,
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def generate_refresh_token():
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


# -----------------------------
# Cookie helpers
# -----------------------------

def set_refresh_cookie(
    response: Response,
    refresh_token: str
):
    response.set_cookie(
        key=COOKIE_NAME,
        value=refresh_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/"
    )


def clear_refresh_cookie(response: Response):
    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        path="/"
    )


# -----------------------------
# Refresh token storage
# -----------------------------

def save_refresh_token(db: Session, user_id: int):
    token = generate_refresh_token()

    refresh_record = RefreshToken(
        user_id=user_id,
        token_hash=hash_refresh_token(token),
        expires_at=datetime.utcnow() + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )
    )

    db.add(refresh_record)

    return token


# -----------------------------
# Register
# -----------------------------

@router.post("/register")
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):
    email = str(data.email).lower()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    user = User(
        name=data.name.strip(),
        email=email,
        password_hash=pwd_context.hash(data.password)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Registration failed"
        )

    return {
        "success": True,
        "message": "Registration successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }


# -----------------------------
# Login
# -----------------------------

@router.post("/login")
def login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    email = str(data.email).lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if not user or not pwd_context.verify(
        data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(user)
    refresh_token = save_refresh_token(db, user.id)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Login failed"
        )

    set_refresh_cookie(response, refresh_token)

    return {
        "success": True,
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }


# -----------------------------
# Refresh access token
# -----------------------------

@router.post("/refresh")
def refresh_access_token(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    refresh_token = request.cookies.get(COOKIE_NAME)

    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token missing. Please log in again."
        )

    token_hash = hash_refresh_token(refresh_token)

    record = db.query(RefreshToken).filter(
        RefreshToken.token_hash == token_hash
    ).first()

    if (
        not record
        or record.revoked_at is not None
        or record.expires_at <= datetime.utcnow()
    ):
        clear_refresh_cookie(response)

        raise HTTPException(
            status_code=401,
            detail="Refresh session expired. Please log in again."
        )

    user = db.query(User).filter(
        User.id == record.user_id
    ).first()

    if not user:
        clear_refresh_cookie(response)

        raise HTTPException(
            status_code=401,
            detail="User account not found"
        )

    record.revoked_at = datetime.utcnow()

    new_refresh_token = save_refresh_token(db, user.id)
    new_access_token = create_access_token(user)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Token refresh failed"
        )

    set_refresh_cookie(response, new_refresh_token)

    return {
        "success": True,
        "access_token": new_access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


# -----------------------------
# Logout
# -----------------------------

@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    refresh_token = request.cookies.get(COOKIE_NAME)

    if refresh_token:
        token_hash = hash_refresh_token(refresh_token)

        record = db.query(RefreshToken).filter(
            RefreshToken.token_hash == token_hash
        ).first()

        if record and record.revoked_at is None:
            record.revoked_at = datetime.utcnow()

            try:
                db.commit()
            except Exception:
                db.rollback()
                raise HTTPException(
                    status_code=500,
                    detail="Logout failed"
                )

    clear_refresh_cookie(response)

    return {
        "success": True,
        "message": "Logged out successfully"
    }


# -----------------------------
# Current user
# -----------------------------

@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "success": True,
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email
        }
    }


# -----------------------------
# Update profile
# -----------------------------

@router.put("/profile")
def update_profile(
    data: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    email = str(data.email).lower()

    existing_user = db.query(User).filter(
        User.email == email,
        User.id != current_user.id
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="This email is already registered"
        )

    current_user.name = data.name.strip()
    current_user.email = email

    try:
        db.commit()
        db.refresh(current_user)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Profile update failed"
        )

    return {
        "success": True,
        "message": "Profile updated successfully",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email
        }
    }


# -----------------------------
# Change password
# -----------------------------

@router.put("/change-password")
def change_password(
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not pwd_context.verify(
        data.current_password,
        current_user.password_hash
    ):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect"
        )

    if pwd_context.verify(
        data.new_password,
        current_user.password_hash
    ):
        raise HTTPException(
            status_code=400,
            detail="New password must be different"
        )

    current_user.password_hash = pwd_context.hash(
        data.new_password
    )

    db.query(RefreshToken).filter(
        RefreshToken.user_id == current_user.id,
        RefreshToken.revoked_at.is_(None)
    ).update(
        {"revoked_at": datetime.utcnow()},
        synchronize_session=False
    )

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Password change failed"
        )

    return {
        "success": True,
        "message": "Password changed successfully. Please log in again."
    }


# -----------------------------
# Google Login
# -----------------------------

@router.post("/google")
def google_login(
    data: GoogleLoginRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=500,
            detail="Google Sign-In is not configured"
        )

    try:
        claims = id_token.verify_oauth2_token(
            data.credential,
            google_requests.Request(),
            GOOGLE_CLIENT_ID
        )
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid Google credential"
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to verify Google credential right now"
        )

    email = claims.get("email")

    if not email or claims.get("email_verified") is not True:
        raise HTTPException(
            status_code=401,
            detail="Google email is not verified"
        )

    email = email.lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    try:
        if not user:
            name = claims.get("name") or email.split("@")[0]

            user = User(
                name=name,
                email=email,
                password_hash=pwd_context.hash(
                    secrets.token_urlsafe(48)
                )
            )

            db.add(user)
            db.flush()

        access_token = create_access_token(user)
        refresh_token = save_refresh_token(db, user.id)

        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Google login failed"
        )

    set_refresh_cookie(response, refresh_token)

    return {
        "success": True,
        "message": "Google login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }
