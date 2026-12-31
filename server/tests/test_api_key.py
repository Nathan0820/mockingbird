import logging
import os
from pathlib import Path

import httpx2
import pytest
from fastapi.testclient import TestClient

from app.main import create_app

KEY = "sk-ant-api03-FAKE-KEY-FOR-TESTS"

SPEND_LIMIT = "You have reached your specified workspace API usage limits. ..."
RETENTION = (
    "In order to access this model, your organization or workspace must have data "
    "retention enabled."
)
NO_WORKSPACE = (
    "This API key is not scoped to a workspace, so this request must include the "
    "anthropic-workspace-id header with the ID of the workspace to use."
)
MONTHLY_CAP = {"error_code": "enforced_spend_limit_reached"}

# What Claude sends, then what the person should be told to do.
ERRORS = [
    (400, "invalid_request_error", SPEND_LIMIT, None, 400, "Raise it under Spend"),
    (400, "invalid_request_error", RETENTION, None, 400, "Turn it on for your"),
    (400, "invalid_request_error", NO_WORKSPACE, None, 400, "for a single workspace"),
    (400, "invalid_request_error", "Something else", None, 400, "tell whoever runs"),
    (401, "authentication_error", "invalid x-api-key", None, 400, "create a new one"),
    (402, "billing_error", "Billing", None, 400, "Check your payment details"),
    (403, "permission_error", "No", None, 400, "Check your role and workspace"),
    (404, "not_found_error", "model: x", None, 400, "Check which models"),
    (429, "rate_limit_error", "Slow down", None, 503, "Wait a minute"),
    (429, "rate_limit_error", "Cap", MONTHLY_CAP, 400, "wait until next month"),
    (500, "api_error", "Oops", None, 503, "Wait a few minutes"),
    (504, "timeout_error", "Slow", None, 503, "Wait a few minutes"),
    (529, "overloaded_error", "Busy", None, 503, "Wait a few minutes"),
]


@pytest.fixture
def client(database, monkeypatch):
    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setenv("DEV_LOGIN", "1")
    return TestClient(create_app())


@pytest.fixture
def claude(monkeypatch):
    """Stands in for Claude's servers. Set .reply; read .requests."""

    class FakeClaude:
        reply = httpx2.Response(200, json={"type": "message", "content": []})
        requests = []

    fake = FakeClaude()
    fake.requests = []

    def handle(_transport, request):
        fake.requests.append(request)
        if isinstance(fake.reply, Exception):
            raise fake.reply
        return fake.reply

    monkeypatch.setattr(httpx2.HTTPTransport, "handle_request", handle)
    return fake


def error_reply(status, kind, message, details=None):
    error = {"type": kind, "message": message}
    if details:
        error["details"] = details
    # Without this header the SDK waits and retries, which only slows the test.
    headers = {"x-should-retry": "false"}
    body = {"type": "error", "error": error}
    return httpx2.Response(status, json=body, headers=headers)


def check(client, key=KEY):
    return client.post("/api/key/check", headers={"Authorization": f"Bearer {key}"})


def test_working_key(client, claude):
    assert check(client).status_code == 204
    [request] = claude.requests
    assert request.headers["authorization"] == f"Bearer {KEY}"
    assert b'"max_tokens":0' in request.content.replace(b" ", b"")


@pytest.mark.parametrize("status,kind,text,details,our_status,advice", ERRORS)
def test_each_error_says_what_to_do(
    client, claude, status, kind, text, details, our_status, advice
):
    claude.reply = error_reply(status, kind, text, details)
    response = check(client)
    assert response.status_code == our_status
    assert advice in response.json()["detail"]


def test_errors_with_the_same_status_get_different_messages(client, claude):
    seen = []
    for status, kind, text, details, *_ in ERRORS:
        if status in (400, 429):
            claude.reply = error_reply(status, kind, text, details)
            seen.append(check(client).json()["detail"])
    assert len(set(seen)) == len(seen) == 6


def test_claude_unreachable(client, claude, monkeypatch):
    monkeypatch.setattr("time.sleep", lambda _seconds: None)
    claude.reply = httpx2.ConnectError("no network")
    response = check(client)
    assert response.status_code == 503
    assert "Couldn't reach Claude" in response.json()["detail"]


@pytest.mark.parametrize("header", [None, "", "Bearer ", "Basic abc", KEY])
def test_missing_key(client, claude, header):
    headers = {} if header is None else {"Authorization": header}
    response = client.post("/api/key/check", headers=headers)
    assert response.status_code == 400
    assert "Enter your Claude API key" in response.json()["detail"]
    assert not claude.requests


@pytest.mark.parametrize("key", ["sk-ant two words", "sk-ant-é", "x" * 501])
def test_malformed_key_is_not_sent_or_repeated(client, claude, key):
    header = f"Bearer {key}".encode("latin-1")
    response = client.post("/api/key/check", headers={"Authorization": header})
    assert response.status_code == 400
    assert key not in response.text
    assert not claude.requests


def test_signed_out_visitor_cannot_use_the_server_to_test_keys(claude, monkeypatch):
    monkeypatch.delenv("DEV_LOGIN", raising=False)
    assert check(TestClient(create_app())).status_code == 401
    assert not claude.requests


def test_key_never_leaks(client, claude, caplog, capfd, monkeypatch):
    # The most talkative logging there is.
    caplog.set_level(logging.DEBUG)
    monkeypatch.setenv("ANTHROPIC_LOG", "debug")
    monkeypatch.setattr("time.sleep", lambda _seconds: None)
    logging.getLogger("anthropic").setLevel(logging.DEBUG)

    responses = [check(client)]
    for status, kind, text, details, *_ in ERRORS:
        # Even if Claude repeats the key back to us.
        claude.reply = error_reply(status, kind, text, details)
        responses.append(check(client))
    claude.reply = error_reply(401, "authentication_error", f"Bad key {KEY}")
    echoed = check(client)
    claude.reply = httpx2.ConnectError("no network")
    responses.append(check(client))

    assert len(claude.requests) > len(ERRORS)
    for response in [*responses, echoed]:
        assert KEY not in response.text
        assert KEY not in str(response.headers)
    assert caplog.records, "logging was not captured, so this test proves nothing"
    out, err = capfd.readouterr()
    for place in (caplog.text, out, err):
        assert KEY not in place
    folder = Path(os.environ["DATABASE_URL"].removeprefix("sqlite:///")).parent
    files = [path for path in folder.rglob("*") if path.is_file()]
    assert files
    for path in files:
        assert KEY.encode() not in path.read_bytes(), path
