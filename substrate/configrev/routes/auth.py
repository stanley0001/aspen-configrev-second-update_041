from fastapi import APIRouter, HTTPException

from configrev.auth import issue_token
from configrev.models import user_store
from configrev.schemas import LoginRequest, LoginResponse


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest) -> LoginResponse:
    user = user_store.by_username(payload.username)
    if user is None or user.password != payload.password:
        raise HTTPException(status_code=401, detail="invalid credentials")
    return LoginResponse(token=issue_token(user.user_id), user_id=user.user_id)
