from typing import Annotated

from fastapi import Depends, HTTPException, Request
from pydantic import BaseModel

from app.store import LOCAL_USER_ID


class User(BaseModel):
    id: int
    name: str


def current_user(request: Request) -> User:
    # shortcut: one fixed user and no real sign-in, replace in S4-02
    if request.app.state.dev_login:
        return User(id=LOCAL_USER_ID, name="Local user")
    raise HTTPException(status_code=401, detail="Sign in to continue.")


CurrentUser = Annotated[User, Depends(current_user)]
