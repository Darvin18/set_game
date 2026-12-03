import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

router = APIRouter()


class LeaderboardEntry(BaseModel):
    name: str = Field(min_length=1)
    score: int = Field(ge=0, le=2**63 - 1, strict=True)
    time: int = Field(ge=0, le=2**63 - 1, strict=True)


def initialize_leaderboard(path: Path):
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS entries (
                name TEXT NOT NULL,
                score INTEGER NOT NULL,
                time INTEGER NOT NULL
            )
            """
        )


@router.get("/leaderboard")
def get_leaderboard(request: Request):
    with closing(sqlite3.connect(request.app.state.leaderboard_path)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT name, score, time
            FROM entries
            ORDER BY score DESC, time ASC, rowid ASC
            LIMIT 10
            """
        ).fetchall()

    return {"entries": [dict(row) for row in rows]}


@router.post("/leaderboard", status_code=201)
def add_leaderboard_entry(entry: LeaderboardEntry, request: Request):
    with closing(sqlite3.connect(request.app.state.leaderboard_path)) as connection, connection:
        connection.execute(
            "INSERT INTO entries (name, score, time) VALUES (?, ?, ?)",
            (entry.name, entry.score, entry.time),
        )

    return {"ok": True}
