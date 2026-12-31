"""Chooses the topic and difficulty, with the same rules as the terminal skill."""

import random

from app.store import PastSession

TOPICS = [
    "arrays",
    "strings",
    "hash maps and sets",
    "two pointers and sliding window",
    "stacks and queues",
    "linked lists",
    "binary trees",
    "BFS/DFS on grids or graphs",
    "binary search",
    "sorting and intervals",
    "recursion and backtracking",
    "1-D dynamic programming",
    "heaps and priority queues",
    "small class design",
]


def pick_topic(past: list[PastSession]) -> str:
    """`past` is newest first."""
    recent = {session.topic for session in past[:3]}
    return random.choice([topic for topic in TOPICS if topic not in recent])


def pick_difficulty(past: list[PastSession]) -> str:
    """`past` is newest first."""
    # Sessions without a score are skipped, so quitting early doesn't reset the level.
    scored = [session for session in past if session.score is not None]
    if scored and scored[0].score <= 5:
        return "easy"
    # Any other recorded difficulty, or none, counts as easy.
    strong = [
        session.score >= 8 and session.difficulty in ("medium", "harder medium")
        for session in scored[:2]
    ]
    return "harder medium" if strong == [True, True] else "medium"
