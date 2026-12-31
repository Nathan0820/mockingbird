import os

from fastapi import FastAPI

from app import store
from app.auth import CurrentUser


def create_app() -> FastAPI:
    dev_login = os.environ.get("DEV_LOGIN") == "1"
    if dev_login and os.environ.get("APP_ENV") != "local":
        raise RuntimeError(
            "DEV_LOGIN signs everyone in without a password. "
            "Unset it, or set APP_ENV=local on your own computer."
        )

    app = FastAPI(title="Mockingbird")
    app.state.dev_login = dev_login
    if dev_login:
        with store.open_database()() as session:
            store.ensure_local_user(session)

    @app.get("/api/me")
    def me(user: CurrentUser):
        return user

    return app
