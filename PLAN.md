# Mockingbird: plan

A website that runs a 45-minute SWE intern mock coding interview with an AI
interviewer, then writes a scored report. For Nathan and a few friends. Each
person signs in with Google or GitHub and uses their own Claude API key.

Status: planned, nothing built yet.

## What it does

1. **Start:** picks a topic and problem, avoiding recent ones.
2. **Problem panel:** the question stays visible.
3. **Chat:** the interviewer asks one question at a time and hints only when needed.
4. **Editor:** Python highlighting, no autocomplete, tabs for solution and follow-up.
5. **Timer:** 45 minutes, pause and resume, warnings, automatic end.
6. **End:** stop early and go straight to the report.
7. **Code check:** runs only after the interview, in the browser.
8. **Report:** scores, clarification table, bugs, optimal solutions for the core
   and every follow-up, top 3 improvements, progress on past weaknesses.
9. **History:** past sessions and reports, kept on the server.

Also: approved list of people, "delete my data", import of the three existing
terminal sessions.

**Not in this plan:** voice, payments, open sign-up, progress charts, choosing a
topic or difficulty, mobile layout, two interviews back to back.

## Sprints

| Sprint | Result | File |
|---|---|---|
| 1 | You can do a full interview on your laptop | [sprint-1](sprints/sprint-1.md) |
| 2 | You get a report, and history shapes the next interview | [sprint-2](sprints/sprint-2.md) |
| 3 | The interviewer is proven fair and consistent | [sprint-3](sprints/sprint-3.md) |
| 4 | Google and GitHub login, separate private histories | [sprint-4](sprints/sprint-4.md) |
| 5 | Live on the internet for approved friends | [sprint-5](sprints/sprint-5.md) |

Each sprint ends with something you can try. **Stop after sprint 2 and do about
five real interviews.** If you don't prefer it to the terminal version, sprints
3 to 5 are not worth building.

Ticket IDs are `S<sprint>-<number>`. Work goes on a `sprint/<number>` branch, one
branch per ticket, which matches the `deliver-pr` skill. That skill needs a GitHub
repository with the sprint branch already on it, so S1-01 starts there. Tickets
marked **You** need your accounts or your judgment.

## Technical choices

| Part | Choice | Why |
|---|---|---|
| Server | Python 3.12, FastAPI, managed with uv | You already work in Python |
| Page | React and TypeScript, built with Vite | Chat, editor, and timer share one screen; also useful to show in internship applications |
| Moving between pages | React Router | Interview, report, history, and privacy pages |
| Editor | CodeMirror 6 in a small React component | Small, and autocomplete can be left out |
| Database | SQLite, through SQLAlchemy, with Alembic migrations | One file, enough for a few friends; can move to Postgres later |
| Running the candidate's code | Pyodide in the browser | Nobody's code runs on our server |
| Checking the reference solution | Claude's code execution tool, during prep | Runs on Anthropic's servers, so errors are found before the interview and nothing leaks to the page |
| Login | Authlib, Google and GitHub | No passwords to store |
| AI | Official `anthropic` Python SDK, `claude-opus-5-6` | Best default for judging and reasoning |
| Tests and checks | pytest and Ruff (server), Vitest, React Testing Library, and ESLint (page), GitHub Actions | Run on every change |
| Hosting | One Docker container | The server also serves the built page, so there is one thing to deploy |

**Kept out on purpose:** Next.js (the Python server already does that job), a state
library such as Redux (React's own state is enough), and a component library.

`claude-opus-5-6` requires Anthropic to retain API data for 30 days, so tell
friends. An account without that retention gets an error, so show a clear message.

## How an interview works

```
 Browser                          Server                         Claude
 start ------------------------>  pick topic + difficulty
                                  1. PREP  --------------------> hidden plan (JSON),
                                                                 solutions tested
 problem <----------------------  save plan, send statement only
 message + latest code --------->  2. CHAT  --------------------> interviewer reply
 reply, streamed <--------------  save transcript
 end or 45:00 ------------------>  3. CHECK -------------------> test script
 run script in sandbox <--------  send script
 results ----------------------->  4. REPORT -------------------> report (JSON)
 report <-----------------------  save report + focus areas
```

**1. Prep** returns structured data: title, statement, stated requirements,
hidden details with fixed answers, a reference solution, a slow and simple version
to check it against, test inputs, and one main follow-up and two light ones with
their solutions. A follow-up that needs code also gets a slow version and test
inputs. Claude runs the solutions against the slow versions with its code execution
tool, and the interview starts only if they agree. The server, not the AI, picks
the topic at random, applies the difficulty rule, and passes the past tasks to avoid.

**2. Chat** uses fixed instructions plus the hidden plan. Every message carries
the elapsed time, and the code if it changed. The interviewer has one tool, "start
follow-up", which tells the server which follow-up is starting and when to save the
core solution.

**3. Check** happens once the interview is over. Claude writes a test script from the
final code, the transcript, and the plan. This way it uses the candidate's own function
names, handles lists, trees, and classes, and respects assumptions agreed in the chat.
The browser runs it.

**4. Report** is written from the full transcript, code snapshots, and real test
results. The interviewer doesn't take notes during the chat, because the
transcript is a more reliable record.

The instructions are adapted from `interviews/.agents/skills/interview/SKILL.md`.
They are a separate copy, since that file is full of terminal steps. A rule
changed in one place must be changed in the other.

## Rules the build must keep

**API keys**
- Kept in the browser tab only (`sessionStorage`) and sent to our server with each request.
- Never written to the database, logs, error messages, or crash reports. A test proves it.
- Ask for a key scoped to one workspace; organization-wide keys need an extra header.
- Clear messages for:

  | Error | Meaning |
  |---|---|
  | 400 | Three cases to tell apart: the person's own spending limit is reached, the account lacks 30-day data retention, or an organization-wide key is missing its workspace |
  | 401 | Wrong or expired key |
  | 402 | Billing problem |
  | 403 | Not allowed |
  | 404 | Model not available |
  | 429 | Too many requests, or the monthly cap is reached; for the cap, waiting a minute won't help |
  | 500, 504, 529 | Problem or overload at Claude; try again |

**Hidden plan**
- Never sent to the page before the interview ends. A test checks every response.

**Running code**
- The candidate's code runs in a sandboxed frame that cannot reach the site, the
  login, or the key.
- Inside the frame it runs in a Web Worker, which the page shuts down after a time
  limit, so an endless loop can't freeze the page.
- The candidate's code never runs during the interview.

**Conversation history**
- Only ever added to, never edited, and full replies are stored, not just the
  text. The API ties Claude's reasoning to the unchanged conversation.
- The exact instructions, tool list, and model name are saved with each interview and
  reused until it ends. Claude rejects a conversation whose earlier instructions
  changed, so new instructions apply to new interviews only.
- Instructions and plan are cached to cut cost.

**Privacy**
- Every database query is limited to the signed-in person. Tests try to read
  another person's session and must fail.
- As owner you can read the database. The site says so.

## Data stored

| Table | Holds |
|---|---|
| `users` | name, email, created date |
| `identities` | Google or GitHub ID linked to a user |
| `interviews` | topic, task, difficulty, status, start, pauses, last seen, end, hidden plan, instructions, tool list, model, follow-ups started |
| `messages` | full transcript, in order, with times |
| `code_snapshots` | solution and follow-up code over time |
| `reports` | scores, report content, focus areas, test script, test results |

## Risks

| Risk | What we do |
|---|---|
| Unfair scores or accidental hints | Sprint 3 tests this with scripted candidates before friends use it |
| Reference solution is wrong | Prep tests it against a slow, simple version before the interview starts. After the interview, a test where they still disagree is dropped and flagged, never counted against the candidate |
| Test script is wrong | It must pass with the reference solution first; if it doesn't, it is rewritten once, then the report is marked "by reading only" |
| Cost per interview is unknown | Rough guess is $1-2. S1-10 measures it before going further |
| Friends won't set up API billing | Ask them now, before building; the alternative is your key with a limit per person, which changes sprints 4 and 5 |
| Losing everyone's history | Daily backups and a tested restore in sprint 5 |

## Decisions for you

1. **Will friends set up a Claude Console account with billing?** (now) Ask them
   before sprint 1.
2. **Web address** (before sprint 5). The app is called Mockingbird; avoid "Google" in
   the address.
3. **Hosting provider** (S5-01). I'll compare current prices then.
4. **Who is on the approved list** (S4-04).
