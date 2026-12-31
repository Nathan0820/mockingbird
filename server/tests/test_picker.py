import random

import pytest

from app.picker import TOPICS, pick_difficulty, pick_topic
from app.store import PastSession


def history(*sessions):
    """Newest first, as (difficulty, score)."""
    return [PastSession("arrays", difficulty, score) for difficulty, score in sessions]


def possible_topics(*recent):
    """Every topic that can come up after these, newest first."""
    past = [PastSession(topic, "medium", 7) for topic in recent]
    random.seed(0)
    return {pick_topic(past) for _ in range(1000)}


def test_there_are_14_topics():
    assert len(set(TOPICS)) == len(TOPICS) == 14


@pytest.mark.parametrize("count", [0, 1, 2, 3])
def test_recent_topics_are_skipped(count):
    assert possible_topics(*TOPICS[:count]) == set(TOPICS[count:])


def test_only_the_last_three_topics_are_skipped():
    assert possible_topics(*TOPICS[:5]) == set(TOPICS[3:])


@pytest.mark.parametrize(
    "past,expected",
    [
        ([], "medium"),
        ([("medium", 5)], "easy"),
        ([("medium", 6)], "medium"),
        ([("medium", 9)], "medium"),
        ([("medium", 8), ("medium", 8)], "harder medium"),
        ([("medium", 8), ("medium", 7)], "medium"),
        ([("medium", 7), ("medium", 8)], "medium"),
        ([("harder medium", 8), ("harder medium", 9)], "harder medium"),
        ([("harder medium", 5), ("medium", 9)], "easy"),
        ([("medium", 9), ("easy", 9)], "medium"),
        ([("easy", 6), ("medium", 3)], "medium"),
        ([("medium", 8), ("", 8)], "medium"),
        ([("medium", 8), ("medium", 8), ("medium", 2)], "harder medium"),
        # Sessions that ended without a score.
        ([("medium", None)], "medium"),
        ([("medium", None), ("medium", 4)], "easy"),
        ([("medium", 8), ("medium", None), ("medium", 8)], "harder medium"),
    ],
)
def test_difficulty(past, expected):
    assert pick_difficulty(history(*past)) == expected
