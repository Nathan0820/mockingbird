import re
from typing import Annotated

import anthropic
from fastapi import Depends, HTTPException, Request
from fastapi.responses import JSONResponse

MODEL = "claude-opus-5-6"

ACCOUNT_PROBLEM = 400
TRY_AGAIN = 503


def claude_for_request(request: Request) -> anthropic.Anthropic:
    """A client using the person's own key, which lasts for this request only."""
    scheme, _, key = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not key:
        raise HTTPException(ACCOUNT_PROBLEM, "Enter your Claude API key to continue.")
    if not re.fullmatch(r"[!-~]{1,500}", key):
        raise HTTPException(
            ACCOUNT_PROBLEM,
            "That doesn't look like a Claude API key. Copy all of it and try again.",
        )
    return anthropic.Anthropic(api_key=key)


Claude = Annotated[anthropic.Anthropic, Depends(claude_for_request)]


def check_key(claude: anthropic.Anthropic) -> None:
    # A real request, because looking up the model would miss billing, spending limit
    # and data retention problems. Zero output tokens keeps the cost near nothing.
    claude.with_options(timeout=20).messages.create(
        model=MODEL, max_tokens=0, messages=[{"role": "user", "content": "Hi"}]
    )


def explain(error: anthropic.APIError) -> tuple[int, str]:
    """Our status code, and a message that says what to do next.

    Never include Claude's own text: it goes to the page, and we don't control it.
    """
    if isinstance(error, anthropic.APIConnectionError):
        return TRY_AGAIN, "Couldn't reach Claude. Wait a moment, then try again."

    if error.type == "invalid_request_error":
        # These three have no error code, so the documented wording is all there is.
        text = str(error).lower()
        if "api usage limits" in text:
            return ACCOUNT_PROBLEM, (
                "You've reached the spending limit set on your Claude account. "
                "Raise it under Spend limits in the Claude Console, "
                "or wait until it resets."
            )
        if "data retention" in text:
            return ACCOUNT_PROBLEM, (
                "Your Claude account doesn't allow the 30-day data retention that "
                "Claude Opus 5.6 needs. Turn it on for your workspace in the "
                "Claude Console, or use a key from a workspace that has it."
            )
        if "anthropic-workspace-id" in text:
            return ACCOUNT_PROBLEM, (
                "This key covers your whole organization. Create a key for a single "
                "workspace in the Claude Console and use that one."
            )
        return ACCOUNT_PROBLEM, (
            "Claude couldn't accept this request. Try again. If it keeps happening, "
            "tell whoever runs Mockingbird."
        )

    if error.type == "rate_limit_error":
        if error.error_code == "enforced_spend_limit_reached":
            return ACCOUNT_PROBLEM, (
                "Your Claude account has reached its monthly cap, so waiting a few "
                "minutes won't help. Request a higher limit in the Claude Console, "
                "or wait until next month."
            )
        return TRY_AGAIN, (
            "Too many requests to Claude right now. Wait a minute, then try again."
        )

    messages = {
        "authentication_error": (
            "This key is wrong, expired, or turned off. Check that you copied all of "
            "it, or create a new one in the Claude Console."
        ),
        "billing_error": (
            "There's a billing problem on your Claude account. Check your payment "
            "details in the Claude Console."
        ),
        "permission_error": (
            "This key isn't allowed to use Claude here. Check your role and workspace "
            "in the Claude Console, or create a key in another workspace."
        ),
        "not_found_error": (
            "Your Claude account can't use Claude Opus 5.6. Check which models your "
            "workspace allows in the Claude Console."
        ),
    }
    if error.type in messages:
        return ACCOUNT_PROBLEM, messages[error.type]
    return TRY_AGAIN, "Claude is having problems. Wait a few minutes, then try again."


def show_claude_error(_request: Request, error: anthropic.APIError) -> JSONResponse:
    status, message = explain(error)
    return JSONResponse({"detail": message}, status)
