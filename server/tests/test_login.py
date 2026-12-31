import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("DEV_LOGIN", raising=False)


@pytest.mark.parametrize("app_env", [None, "", "production", "LOCAL"])
def test_refuses_to_start_with_dev_login_outside_local(monkeypatch, app_env):
    monkeypatch.setenv("DEV_LOGIN", "1")
    if app_env is not None:
        monkeypatch.setenv("APP_ENV", app_env)
    with pytest.raises(RuntimeError, match="DEV_LOGIN"):
        create_app()


def test_dev_login_signs_in_locally(monkeypatch, database):
    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setenv("DEV_LOGIN", "1")
    response = TestClient(create_app()).get("/api/me")
    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "Local user"}


@pytest.mark.parametrize("app_env", [None, "local"])
def test_signed_out_without_dev_login(monkeypatch, app_env):
    if app_env is not None:
        monkeypatch.setenv("APP_ENV", app_env)
    assert TestClient(create_app()).get("/api/me").status_code == 401
