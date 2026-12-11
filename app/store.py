import logging
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from fastapi import HTTPException
from app.models import Idea, IdeaRequest

logger = logging.getLogger(__name__)


class IdeaStore:
    def _connect(self) -> sqlite3.Connection:
        db_path = os.getenv("DATABASE_PATH", os.getenv("DB_PATH", "data/ideas.db"))
        path = Path(db_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    def find_all(self) -> list[Idea]:
        try:
            with closing(self._connect()) as conn:
                rows = conn.execute(
                    "SELECT id, title, category FROM ideas ORDER BY id"
                ).fetchall()
                return [
                    Idea(id=row["id"], title=row["title"], category=row["category"])
                    for row in rows
                ]
        except sqlite3.Error:
            logger.exception("Database read failed")
            raise HTTPException(status_code=500, detail="Unable to load ideas")

    def find_by_id(self, idea_id: int) -> Idea | None:
        try:
            with closing(self._connect()) as conn:
                row = conn.execute(
                    "SELECT id, title, category FROM ideas WHERE id = ?",
                    (idea_id,),
                ).fetchone()
                if row is None:
                    return None
                return Idea(id=row["id"], title=row["title"], category=row["category"])
        except sqlite3.Error:
            logger.exception("Database lookup failed")
            raise HTTPException(status_code=500, detail="Unable to retrieve the idea")

    def add(self, request: IdeaRequest) -> Idea:
        try:
            with closing(self._connect()) as conn:
                cursor = conn.execute(
                    "INSERT INTO ideas (title, category) VALUES (?, ?)",
                    (request.title, request.category),
                )
                conn.commit()
                return Idea(
                    id=cursor.lastrowid,
                    title=request.title,
                    category=request.category,
                )
        except sqlite3.Error:
            logger.exception("Database insert failed")
            raise HTTPException(status_code=500, detail="Unable to save the idea")

    def delete(self, idea_id: int) -> bool:
        try:
            with closing(self._connect()) as conn:
                cursor = conn.execute(
                    "DELETE FROM ideas WHERE id = ?",
                    (idea_id,),
                )
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.Error:
            logger.exception("Database delete failed")
            raise HTTPException(status_code=500, detail="Unable to delete the idea")
