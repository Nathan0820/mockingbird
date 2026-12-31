"""All database reads and writes. Anything personal takes the owner's user_id."""

import os
from pathlib import Path
from typing import Any, NamedTuple

from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, sessionmaker

from app.models import Interview, Report, User

LOCAL_USER_ID = 1


class PastSession(NamedTuple):
    topic: str
    difficulty: str
    score: int | None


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


def list_past_sessions(session: Session, user_id: int) -> list[PastSession]:
    """Newest first. The score is the report's `scores["overall"]`, if there is one."""
    rows = session.execute(
        select(Interview.topic, Interview.difficulty, Report.scores)
        .outerjoin(Report)
        .where(Interview.user_id == user_id)
        .order_by(Interview.started_at.desc(), Interview.id.desc())
    )
    return [
        PastSession(topic, difficulty, (scores or {}).get("overall"))
        for topic, difficulty, scores in rows
    ]
