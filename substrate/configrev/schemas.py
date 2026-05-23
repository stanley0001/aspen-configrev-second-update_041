from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    user_id: str


class ConfigCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    settings: Dict[str, Any] = Field(default_factory=dict)


class ConfigUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=80)
    settings: Optional[Dict[str, Any]] = None


class ConfigView(BaseModel):
    config_id: str
    owner_id: str
    name: str
    settings: Dict[str, Any]
    revision: int
