import os
import sqlite3
from typing import Any, Dict, List, Optional

from config import DATABASE_PATH, DEFAULT_ATTACK, DEFAULT_AGILITY, DEFAULT_DEFENSE, DEFAULT_HP, DEFAULT_INSTINCT, DEFAULT_INTELLIGENCE

os.makedirs("data", exist_ok=True)


def get_conn():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS players (
        user_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'challenger',
        level INTEGER NOT NULL DEFAULT 1,
        xp INTEGER NOT NULL DEFAULT 0,
        hp INTEGER NOT NULL DEFAULT 100,
        max_hp INTEGER NOT NULL DEFAULT 100,
        attack INTEGER NOT NULL DEFAULT 10,
        defense INTEGER NOT NULL DEFAULT 5,
        agility INTEGER NOT NULL DEFAULT 5,
        intelligence INTEGER NOT NULL DEFAULT 5,
        instinct INTEGER NOT NULL DEFAULT 5,
        power_name TEXT DEFAULT '',
        power_desc TEXT DEFAULT '',
        power_condition TEXT DEFAULT '',
        awakened INTEGER NOT NULL DEFAULT 0,
        mentor TEXT DEFAULT '',
        element TEXT DEFAULT '',
        precept TEXT DEFAULT '',
        grade TEXT NOT NULL DEFAULT 'bronze',
        mastery_points INTEGER NOT NULL DEFAULT 0,
        skill_points INTEGER NOT NULL DEFAULT 0,
        alive INTEGER NOT NULL DEFAULT 1
    )
    """)

    conn.commit()
    conn.close()


def upsert_player(user_id: int, name: str):
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("SELECT user_id FROM players WHERE user_id = ?", (user_id,))
    exists = cur.fetchone()

    if exists is None:
        cur.execute("""
        INSERT INTO players (
            user_id, name, hp, max_hp, attack, defense, agility, intelligence, instinct
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id, name, DEFAULT_HP, DEFAULT_HP,
            DEFAULT_ATTACK, DEFAULT_DEFENSE, DEFAULT_AGILITY,
            DEFAULT_INTELLIGENCE, DEFAULT_INSTINCT
        ))
    else:
        cur.execute("UPDATE players SET name = ? WHERE user_id = ?", (name, user_id))

    conn.commit()
    conn.close()


def get_player(user_id: int) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM players WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def list_players() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM players ORDER BY level DESC, xp DESC, name ASC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def list_alive_players() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM players WHERE alive = 1 ORDER BY level DESC, xp DESC")
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_player(user_id: int, **fields):
    if not fields:
        return

    allowed = {
        "name", "role", "level", "xp", "hp", "max_hp", "attack", "defense",
        "agility", "intelligence", "instinct", "power_name", "power_desc",
        "power_condition", "awakened", "mentor", "element", "precept",
        "grade", "mastery_points", "skill_points", "alive"
    }

    safe_fields = {k: v for k, v in fields.items() if k in allowed}
    if not safe_fields:
        return

    conn = get_conn()
    cur = conn.cursor()

    set_clause = ", ".join([f"{k} = ?" for k in safe_fields.keys()])
    values = list(safe_fields.values()) + [user_id]

    cur.execute(f"UPDATE players SET {set_clause} WHERE user_id = ?", values)
    conn.commit()
    conn.close()