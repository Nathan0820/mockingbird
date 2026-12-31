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

Open <http://localhost:5173>. It should say "Signed in as Local user".

If a port is in use, stop whatever is using 8000 (server) or 5173 (page) and try again.

## Before you push

```bash
make check   # linting, tests, and the page build, the same as on GitHub
```

## Settings

`make dev` sets both of these for you.

| Variable | Meaning |
|---|---|
| `APP_ENV` | `local` on your own computer. Anything else, or unset, counts as live. |
| `DEV_LOGIN` | `1` signs everyone in as one local user, with no password. The server refuses to start with it unless `APP_ENV` is `local`. |
