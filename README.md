# Mockingbird

Practice 45-minute SWE intern coding interviews with an AI interviewer. See
[PLAN.md](PLAN.md) for what is being built.

## Start it on your computer

You need [uv](https://docs.astral.sh/uv/getting-started/installation/),
[Node.js](https://nodejs.org/) 22.22.2 or newer, and `make`. uv installs Python 3.12
if you don't have it.

```bash
git clone https://github.com/Nathan0820/mockingbird.git
cd mockingbird
make setup   # first time, and after dependencies change
make dev     # starts the server and the page; Ctrl+C stops both
```

Open <http://localhost:5173>. It should say "Signed in as Local user" and ask for a
[Claude API key](https://platform.claude.com/keys/api-keys). Enter keys only there,
never in a file or a chat. The page keeps the key until you close the tab, and the
server never saves it.

If a port is in use, stop whatever is using 8000 (server) or 5173 (page) and try again.

## Before you push

```bash
make check   # linting, tests, and the page build, the same as on GitHub
```

## Change the database

`make dev` brings your database up to date each time it starts. After editing
`server/app/models.py`, create a migration, read it, and commit it:

```bash
cd server
uv run alembic upgrade head
uv run alembic revision --autogenerate -m "what changed"
```

## Settings

`make dev` sets the first two for you.

| Variable | Meaning |
|---|---|
| `APP_ENV` | `local` on your own computer. Anything else, or unset, counts as live. |
| `DEV_LOGIN` | `1` signs everyone in as one local user, with no password. The server refuses to start with it unless `APP_ENV` is `local`. |
| `DATABASE_URL` | Where the data is kept. Defaults to `server/mockingbird.db`, which git ignores. |
