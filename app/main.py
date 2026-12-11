import logging
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from app.models import Idea, IdeaRequest
from app.store import IdeaStore

logger = logging.getLogger(__name__)

DATABASE_PATH = os.getenv("DATABASE_PATH", os.getenv("DB_PATH", "data/ideas.db"))
APP_ENV = os.getenv("APP_ENV", "development")
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")


class IdeaCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)


def connect():
    db_path = os.getenv("DATABASE_PATH", os.getenv("DB_PATH", "data/ideas.db"))
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def initialize():
    schema = Path(__file__).with_name("schema.sql").read_text()
    with closing(connect()) as conn:
        conn.executescript(schema)
        count = conn.execute("SELECT COUNT(*) FROM ideas").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO ideas (id, title, category) VALUES (?, ?, ?)",
                [
                    (1, "Start a coding club", "clubs"),
                    (2, "Create a campus garden", "environment"),
                ],
            )
        conn.commit()


def create_app() -> FastAPI:
    initialize()
    app = FastAPI(title="Campus Idea Board")
    store = IdeaStore()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[FRONTEND_ORIGIN],
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type"],
    )

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        return JSONResponse(status_code=400, content={"message": "Invalid request"})

    @app.exception_handler(Exception)
    async def unhandled_exception(request: Request, exc: Exception):
        logger.exception("Unhandled server error")
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    @app.get("/api/hello")
    def hello():
        return {"message": "Hello, Toni Akindele. Welcome to my Campus Idea Board!"}

    @app.get("/api/ideas", response_model=list[Idea])
    def get_ideas() -> list[Idea]:
        return store.find_all()

    @app.get("/api/ideas/{idea_id}", response_model=Idea)
    def get_idea(idea_id: int) -> Idea:
        idea = store.find_by_id(idea_id)
        if idea is None:
            raise HTTPException(status_code=404, detail="Idea not found")
        return idea

    @app.post("/api/ideas", status_code=201)
    def create_idea(idea: IdeaCreate) -> Idea:
        title = idea.title.strip()
        category = idea.category.strip()

        if not title or not category:
            raise HTTPException(
                status_code=400,
                detail="Title and category cannot be empty",
            )

        return store.add(IdeaRequest(title=title, category=category))

    @app.delete("/api/ideas/{idea_id}")
    def delete_idea(idea_id: int):
        deleted = store.delete(idea_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Idea not found")
        return {"message": "Idea successfully removed"}

    return app


app = create_app()
