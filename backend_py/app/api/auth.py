from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.db.session import get_db
from app.models.role import Role
from app.models.user import User
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    AuthResponse,
    UserPublic,
    AuthData,
    ErrorResponse,
)


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> AuthResponse:
    existing = db.query(User).filter(User.phone == payload.phone.strip()).first()
    if existing:
        # Mirror ValidationError from Node ("Phone already registered")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "Phone already registered", "code": "VALIDATION_ERROR"},
        )

    user = User(
        name=payload.name.strip(),
        phone=payload.phone.strip(),
        role=Role.USER,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"userId": user.id, "role": user.role})

    user_public = UserPublic(
        id=user.id,
        name=user.name,
        phone=user.phone,
        role=user.role,
        createdAt=user.created_at,
    )
    return AuthResponse(data=AuthData(user=user_public, token=token))


@router.post(
    "/login",
    response_model=AuthResponse | ErrorResponse,
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = (
        db.query(User)
        .filter(
            User.name == payload.name.strip(),
            User.phone == payload.phone.strip(),
        )
        .first()
    )
    if not user:
        return ErrorResponse(error="Invalid name or phone", code="UNAUTHORIZED")

    token = create_access_token({"userId": user.id, "role": user.role})
    user_public = UserPublic(
        id=user.id,
        name=user.name,
        phone=user.phone,
        role=user.role,
        createdAt=user.created_at,
    )
    return AuthResponse(data=AuthData(user=user_public, token=token))

