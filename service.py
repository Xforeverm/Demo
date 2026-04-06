"""
@FileName       :service.py
@Time           :2026/4/7 00:00
@Author         :XMAN
@Description:   :
"""

from __future__ import annotations

import sqlite3

from fastapi import HTTPException

from database import get_conn
from model import (
    get_user_by_email,
    get_user_by_id,
    get_user_by_username,
    insert_user,
    list_users,
    soft_delete_user,
    update_user,
)
from schema import UserCreate, UserUpdate


def create_user(payload: UserCreate) -> dict:
    with get_conn() as conn:
        try:
            return insert_user(conn, payload.username, payload.email, payload.full_name)
        except sqlite3.IntegrityError:
            if get_user_by_username(conn, payload.username) is not None:
                raise HTTPException(status_code=409, detail="Username already exists")
            if get_user_by_email(conn, payload.email) is not None:
                raise HTTPException(status_code=409, detail="Email already exists")
            raise HTTPException(status_code=409, detail="User already exists")


def page_users(*, page: int, page_size: int) -> tuple[int, list[dict]]:
    offset = (page - 1) * page_size
    with get_conn() as conn:
        return list_users(conn, offset=offset, limit=page_size)


def get_user_detail(user_id: int) -> dict:
    with get_conn() as conn:
        user = get_user_by_id(conn, user_id, include_deleted=False)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return user


def update_user_detail(user_id: int, payload: UserUpdate) -> dict:
    with get_conn() as conn:
        try:
            user = update_user(
                conn,
                user_id,
                username=payload.username,
                email=payload.email,
                full_name=payload.full_name,
            )
        except sqlite3.IntegrityError:
            if payload.username and get_user_by_username(conn, payload.username) is not None:
                raise HTTPException(status_code=409, detail="Username already exists")
            if payload.email and get_user_by_email(conn, payload.email) is not None:
                raise HTTPException(status_code=409, detail="Email already exists")
            raise HTTPException(status_code=409, detail="Duplicate field")

        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return user


def delete_user(user_id: int) -> None:
    with get_conn() as conn:
        ok = soft_delete_user(conn, user_id)
        if not ok:
            raise HTTPException(status_code=404, detail="User not found")
