from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.api.deps import get_current_user
from app.core.audit import audit_logger
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token, decode_refresh_token
from app.schemas.schemas import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse, UserProfile
from app.services.store import store

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserProfile, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request) -> UserProfile:
    try:
        user = store.register_user(payload.email, payload.full_name, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    audit_logger.record("USER_REGISTER", "/api/v1/auth/register", user_id=user["id"], ip_address=request.client.host if request.client else None)
    return UserProfile(
        id=user["id"],
        email=user["email"],
        full_name=user["full_name"],
        role=user["role"],
        language=user["language"],
        theme=user["theme"],
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request) -> TokenResponse:
    user = store.authenticate(payload.email, payload.password)
    if not user:
        audit_logger.record("USER_LOGIN_FAILED", "/api/v1/auth/login", metadata={"email": payload.email})
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    access = create_access_token(user["id"], role=user["role"], extra={"email": user["email"], "name": user["full_name"]})
    refresh = create_refresh_token(user["id"], role=user["role"])
    audit_logger.record("USER_LOGIN", "/api/v1/auth/login", user_id=user["id"], ip_address=request.client.host if request.client else None)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in_seconds=settings.access_token_expire_minutes * 60,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshRequest) -> TokenResponse:
    decoded = decode_refresh_token(payload.refresh_token)
    if not decoded:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")
    uid = decoded["sub"]
    role = decoded.get("role", "analyst")
    access = create_access_token(uid, role=role)
    new_refresh = create_refresh_token(uid, role=role)
    return TokenResponse(
        access_token=access,
        refresh_token=new_refresh,
        expires_in_seconds=settings.access_token_expire_minutes * 60,
    )


@router.get("/me", response_model=UserProfile)
def me(current_user: dict = Depends(get_current_user)) -> UserProfile:
    return UserProfile(
        id=current_user["id"],
        email=current_user.get("email", ""),
        full_name=current_user.get("full_name", "Analyst"),
        role=current_user.get("role", "analyst"),
        language=current_user.get("language", "en"),
        theme=current_user.get("theme", "dark"),
    )
