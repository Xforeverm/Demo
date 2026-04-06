"""
@FileName       :controller.py
@Time           :2026/4/6 23:55
@Author         :XMAN
@Description:   :
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

DB_PATH = Path(os.environ.get("DB_PATH", "data.sqlite3")).resolve()

_USERS_TABLE_SQL = """
                   CREATE TABLE IF NOT EXISTS users
                   (
                       id
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       username
                       TEXT
                       NOT
                       NULL,
                       email
                       TEXT
                       NOT
                       NULL,
                       full_name
                       TEXT,
                       created_at
                       DATETIME
                       NOT
                       NULL,
                       updated_at
                       DATETIME
                       NOT
                       NULL,
                       deleted_at
                       DATETIME
                   ); \
                   """

_USERS_TABLE_SQL_NEW = """
                       CREATE TABLE users__new
                       (
                           id         INTEGER PRIMARY KEY AUTOINCREMENT,
                           username   TEXT     NOT NULL,
                           email      TEXT     NOT NULL,
                           full_name  TEXT,
                           created_at DATETIME NOT NULL,
                           updated_at DATETIME NOT NULL,
                           deleted_at DATETIME
                       ); \
                       """


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_conn() as conn:
        conn.execute(_USERS_TABLE_SQL)

        info = conn.execute("PRAGMA table_info(users);").fetchall()
        if info:
            type_map = {r["name"]: (r["type"] or "").upper() for r in info}
            if (
                    type_map.get("created_at") == "TEXT"
                    or type_map.get("updated_at") == "TEXT"
                    or type_map.get("deleted_at") == "TEXT"
            ):
                conn.execute("BEGIN;")
                try:
                    conn.execute("DROP INDEX IF EXISTS ux_users_username_active;")
                    conn.execute("DROP INDEX IF EXISTS ux_users_email_active;")
                    conn.execute("DROP TABLE IF EXISTS users__new;")
                    conn.execute(_USERS_TABLE_SQL_NEW)
                    conn.execute(
                        """
                        INSERT INTO users__new (id, username, email, full_name, created_at, updated_at, deleted_at)
                        SELECT id, username, email, full_name, created_at, updated_at, deleted_at
                        FROM users;
                        """
                    )
                    conn.execute("DROP TABLE users;")
                    conn.execute("ALTER TABLE users__new RENAME TO users;")
                except Exception:
                    conn.execute("ROLLBACK;")
                    raise
                else:
                    conn.execute("COMMIT;")

        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS ux_users_username_active
                ON users(username)
                WHERE deleted_at IS NULL;
            """
        )
        conn.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS ux_users_email_active
                ON users(email)
                WHERE deleted_at IS NULL;
            """
        )
