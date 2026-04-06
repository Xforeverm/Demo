"""
@FileName       :model.py
@Time           :2026/4/06 23:51
@Author         :XMAN
@Description:   :
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

import sqlite3


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def user_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "username": row["username"],
        "email": row["email"],
        "full_name": row["full_name"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def insert_user(conn: sqlite3.Connection, username: str, email: str, full_name: Optional[str]) -> dict[str, Any]:
    now = _now_iso()
    cur = conn.execute(
        """
        INSERT INTO users (username, email, full_name, created_at, updated_at, deleted_at)
        VALUES (?, ?, ?, ?, ?, NULL)
        """,
        (username, email, full_name, now, now),
    )
    user_id = int(cur.lastrowid)
    return get_user_by_id(conn, user_id, include_deleted=False)  # type: ignore[return-value]


def get_user_by_id(conn: sqlite3.Connection, user_id: int, *, include_deleted: bool) -> Optional[dict[str, Any]]:
    row = conn.execute(
        """
        SELECT id, username, email, full_name, created_at, updated_at, deleted_at
        FROM users
        WHERE id = ?
        """,
        (user_id,),
    ).fetchone()
    if row is None:
        return None
    if not include_deleted and row["deleted_at"] is not None:
        return None
    return user_row_to_dict(row)


def get_user_by_username(conn: sqlite3.Connection, username: str) -> Optional[dict[str, Any]]:
    row = conn.execute(
        """
        SELECT id, username, email, full_name, created_at, updated_at, deleted_at
        FROM users
        WHERE username = ? AND deleted_at IS NULL
        """,
        (username,),
    ).fetchone()
    return None if row is None else user_row_to_dict(row)


def get_user_by_email(conn: sqlite3.Connection, email: str) -> Optional[dict[str, Any]]:
    row = conn.execute(
        """
        SELECT id, username, email, full_name, created_at, updated_at, deleted_at
        FROM users
        WHERE email = ? AND deleted_at IS NULL
        """,
        (email,),
    ).fetchone()
    return None if row is None else user_row_to_dict(row)


def list_users(conn: sqlite3.Connection, *, offset: int, limit: int) -> tuple[int, list[dict[str, Any]]]:
    total = conn.execute("SELECT COUNT(1) AS c FROM users WHERE deleted_at IS NULL").fetchone()["c"]
    rows = conn.execute(
        """
        SELECT id, username, email, full_name, created_at, updated_at
        FROM users
        WHERE deleted_at IS NULL
        ORDER BY id DESC
        LIMIT ? OFFSET ?
        """,
        (limit, offset),
    ).fetchall()
    return int(total), [user_row_to_dict(r) for r in rows]


def update_user(
    conn: sqlite3.Connection,
    user_id: int,
    *,
    username: Optional[str],
    email: Optional[str],
    full_name: Optional[str],
) -> Optional[dict[str, Any]]:
    existing = conn.execute(
        "SELECT id FROM users WHERE id = ? AND deleted_at IS NULL",
        (user_id,),
    ).fetchone()
    if existing is None:
        return None

    fields: list[str] = []
    values: list[Any] = []
    if username is not None:
        fields.append("username = ?")
        values.append(username)
    if email is not None:
        fields.append("email = ?")
        values.append(email)
    if full_name is not None:
        fields.append("full_name = ?")
        values.append(full_name)

    if not fields:
        return get_user_by_id(conn, user_id, include_deleted=False)

    fields.append("updated_at = ?")
    values.append(_now_iso())
    values.append(user_id)

    conn.execute(
        f"UPDATE users SET {', '.join(fields)} WHERE id = ? AND deleted_at IS NULL",
        tuple(values),
    )
    return get_user_by_id(conn, user_id, include_deleted=False)


def soft_delete_user(conn: sqlite3.Connection, user_id: int) -> bool:
    cur = conn.execute(
        """
        UPDATE users
        SET deleted_at = ?, updated_at = ?
        WHERE id = ? AND deleted_at IS NULL
        """,
        (_now_iso(), _now_iso(), user_id),
    )
    return cur.rowcount > 0