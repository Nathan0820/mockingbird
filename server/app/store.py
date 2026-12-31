"""All database reads and writes. Anything personal takes the owner's user_id."""

import os
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, sessionmaker

from app.models import Interview, User

LOCAL_USER_ID = 1


def database_url() -> str:
    default = Path(__file__).parents[1] / "mockingbird.db"
    return os.environ.get("DATABASE_URL") or f"sqlite:///{default}"


def open_database() -> sessionmaker[Session]:
    engine = create_engine(database_url())

    @event.listens_for(engine, "connect")
    def enforce_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    return sessionmaker(engine, expire_on_commit=False)


def ensure_local_user(session: Session) -> None:
    session.merge(User(id=LOCAL_USER_ID, name="Local user", email="local@localhost"))
    session.commit()


def create_interview(
    session: Session,
    user_id: int,
    *,
    topic: str,
    task: str,
    difficulty: str,
    hidden_plan: dict[str, Any],
    instructions: str,
    tools: list[Any],
    model: str,
) -> Interview:
    interview = Interview(
        user_id=user_id,
        topic=topic,
        task=task,
        difficulty=difficulty,
        hidden_plan=hidden_plan,
        instructions=instructions,
        tools=tools,
        model=model,
    )
    session.add(interview)
    session.commit()
    return interview


def get_interview(
    session: Session, user_id: int, interview_id: int
) -> Interview | None:
    return session.scalar(
        select(Interview).where(
            Interview.id == interview_id, Interview.user_id == user_id
        )
    )
