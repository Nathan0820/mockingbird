import inspect
from datetime import UTC, datetime, timedelta

import pytest
from alembic import command
from conftest import ALEMBIC
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app import store
from app.models import CodeSnapshot, Identity, Interview, Message, Report, User

NOT_PERSONAL = {"database_url", "open_database", "ensure_local_user"}


@pytest.fixture
def users(session):
    users = [User(name=name, email=f"{name}@example.com") for name in ("ann", "ben")]
    session.add_all(users)
    session.commit()
    return users


def new_interview(session, user_id, **changes):
    fields = {
        "topic": "arrays",
        "task": "count pairs",
        "difficulty": "medium",
        "hidden_plan": {"statement": "Count the pairs."},
        "instructions": "Ask one question at a time.",
        "tools": [{"name": "start_followup"}],
        "model": "claude-opus-5-6",
    }
    return store.create_interview(session, user_id, **fields | changes)


def test_migrations_match_the_models(database):
    command.check(ALEMBIC)


def test_every_personal_function_requires_a_user_id():
    functions = {
        name: function
        for name, function in inspect.getmembers(store, inspect.isfunction)
        if function.__module__ == store.__name__ and name not in NOT_PERSONAL
    }
    assert functions
    for name, function in functions.items():
        user_id = inspect.signature(function).parameters.get("user_id")
        assert user_id and user_id.default is inspect.Parameter.empty, name


def test_user_cannot_load_another_users_interview(session, users):
    ann, ben = users
    interview = new_interview(session, ann.id)
    assert store.get_interview(session, ann.id, interview.id) is interview
    assert store.get_interview(session, ben.id, interview.id) is None


def test_each_interview_keeps_its_own_instructions(database, session, users):
    old = new_interview(session, users[0].id)
    new = new_interview(
        session, users[0].id, instructions="New rules.", tools=[], model="another-model"
    )
    with database() as fresh:
        saved = store.get_interview(fresh, users[0].id, old.id)
        assert saved.instructions == "Ask one question at a time."
        assert saved.tools == [{"name": "start_followup"}]
        assert saved.model == "claude-opus-5-6"
        saved = store.get_interview(fresh, users[0].id, new.id)
        assert (saved.instructions, saved.tools, saved.model) == (
            "New rules.",
            [],
            "another-model",
        )


def test_times_keep_their_time_zone(database, session, users):
    interview = new_interview(session, users[0].id)
    with database() as fresh:
        started = store.get_interview(fresh, users[0].id, interview.id).started_at
    assert started == interview.started_at
    assert started.tzinfo is UTC
    interview.ended_at = datetime(2026, 1, 1)
    with pytest.raises(Exception, match="time zone"):
        session.commit()


def test_interview_needs_a_real_user(session):
    with pytest.raises(IntegrityError):
        new_interview(session, 999)


def test_deleting_a_user_deletes_only_their_data(session, users):
    for user in users:
        interview_id = new_interview(session, user.id).id
        session.add_all(
            [
                Identity(user_id=user.id, provider="google", subject=user.name),
                Message(interview_id=interview_id, role="user", content=[]),
                CodeSnapshot(interview_id=interview_id, kind="solution", code=""),
                Report(
                    interview_id=interview_id, scores={}, content={}, focus_areas=[]
                ),
            ]
        )
    session.commit()
    session.delete(users[0])
    session.commit()
    for table in (User, Identity, Interview, Message, CodeSnapshot, Report):
        assert session.scalar(select(func.count()).select_from(table)) == 1, table


def test_local_user_is_added_once(session):
    store.ensure_local_user(session)
    store.ensure_local_user(session)
    assert session.scalars(select(User.id)).all() == [store.LOCAL_USER_ID]


def test_past_sessions_are_newest_first_and_only_your_own(session, users):
    ann, ben = users
    today = new_interview(session, ann.id, topic="strings")
    older = new_interview(session, ann.id, topic="arrays", difficulty="easy")
    older.started_at -= timedelta(days=1)
    oldest = new_interview(session, ann.id, topic="binary search")
    oldest.started_at -= timedelta(days=2)
    new_interview(session, ben.id, topic="linked lists")
    for interview, scores in ((today, {"overall": 7}), (older, {"overall": None})):
        session.add(
            Report(interview_id=interview.id, scores=scores, content={}, focus_areas=[])
        )
    session.commit()
    assert store.list_past_sessions(session, ann.id) == [
        ("strings", "medium", 7),
        ("arrays", "easy", None),
        ("binary search", "medium", None),
    ]
