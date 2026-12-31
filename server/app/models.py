from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, MetaData, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator


def now() -> datetime:
    return datetime.now(UTC)


class UtcDateTime(TypeDecorator):
    """SQLite drops time zones, so store UTC and put the zone back on reading."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError("Use a time with a time zone, such as now().")
        return value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        return value and value.replace(tzinfo=UTC)


class Base(DeclarativeBase):
    # SQLite migrations can only change constraints that have a name.
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(column_0_label)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {
        datetime: UtcDateTime,
        dict[str, Any]: JSON,
        list[Any]: JSON,
    }


def owned_by(column: str) -> Mapped[int]:
    return mapped_column(ForeignKey(column, ondelete="CASCADE"), index=True)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    created_at: Mapped[datetime] = mapped_column(default=now)


class Identity(Base):
    __tablename__ = "identities"
    __table_args__ = (UniqueConstraint("provider", "subject"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = owned_by("users.id")
    provider: Mapped[str]
    subject: Mapped[str]


class Interview(Base):
    __tablename__ = "interviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = owned_by("users.id")
    topic: Mapped[str]
    task: Mapped[str]
    difficulty: Mapped[str]
    status: Mapped[str] = mapped_column(default="active")
    started_at: Mapped[datetime] = mapped_column(default=now)
    paused_at: Mapped[datetime | None]
    paused_seconds: Mapped[int] = mapped_column(default=0)
    last_seen_at: Mapped[datetime] = mapped_column(default=now)
    ended_at: Mapped[datetime | None]
    hidden_plan: Mapped[dict[str, Any]]
    # Claude rejects a conversation if these change, so each interview keeps its own.
    instructions: Mapped[str]
    tools: Mapped[list[Any]]
    model: Mapped[str]
    followups_started: Mapped[list[Any]] = mapped_column(default=list)


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    interview_id: Mapped[int] = owned_by("interviews.id")
    role: Mapped[str]
    # Every content block exactly as Claude sent it, not just the text.
    content: Mapped[list[Any]]
    created_at: Mapped[datetime] = mapped_column(default=now)


class CodeSnapshot(Base):
    __tablename__ = "code_snapshots"

    id: Mapped[int] = mapped_column(primary_key=True)
    interview_id: Mapped[int] = owned_by("interviews.id")
    kind: Mapped[str]
    code: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=now)


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    interview_id: Mapped[int] = mapped_column(
        ForeignKey("interviews.id", ondelete="CASCADE"), unique=True
    )
    scores: Mapped[dict[str, Any]]
    content: Mapped[dict[str, Any]]
    focus_areas: Mapped[list[Any]]
    test_script: Mapped[str | None]
    test_results: Mapped[dict[str, Any] | None]
    created_at: Mapped[datetime] = mapped_column(default=now)
