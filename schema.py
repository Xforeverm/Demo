"""
@FileName       :schema.py
@Time           :2026/4/6 23:53
@Author         :XMAN
@Description:   :
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, StringConstraints
from typing_extensions import Annotated


Username = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=3, max_length=32, pattern=r"^[a-zA-Z0-9_]+$"),
]


class UserCreate(BaseModel):
    username: Username
    email: EmailStr
    full_name: Optional[str] = Field(default=None, max_length=100)


class UserUpdate(BaseModel):
    username: Optional[Username] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(default=None, max_length=100)


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    created_at: datetime
    updated_at: datetime


class PageMeta(BaseModel):
    page: int
    page_size: int
    total: int


class UserListOut(BaseModel):
    meta: PageMeta
    items: list[UserOut]
