# Sprint 1: a working interview

**Result:** on your laptop, you can start an interview, chat, code, and reach the
end. No report yet. Login is a temporary one that only works locally.

| ID | Ticket | Needs |
|---|---|---|
| S1-01 | Project setup | - |
| S1-02 | Database | S1-01 |
| S1-03 | API key handling | S1-01 |
| S1-04 | Topic and difficulty picker | S1-02 |
| S1-05 | Prep: create the hidden plan | S1-03, S1-04 |
| S1-06 | Interview page and editor | S1-01 |
| S1-07 | Interviewer chat | S1-05, S1-06 |
| S1-08 | Timer | S1-02, S1-06 |
| S1-09 | Autosave and resume | S1-07, S1-08 |
| S1-10 | First real interview (**You**) | all |

### S1-01 Project setup
**You, first:** create the GitHub repository, commit these plan files, and push a
`sprint/1` branch. `deliver-pr` needs both.

Then: FastAPI server, React page (Vite, TypeScript), tests, linting, one command to start both,
and checks that run on GitHub. Temporary local login.
- [ ] `README.md` start steps work from a fresh copy
- [ ] The server refuses to start with the temporary login unless it is in local mode
- [ ] Server and page tests both run on GitHub

### S1-02 Database
The tables in `PLAN.md`, with migrations. All reads and writes go through one module.
- [ ] Every function that reads personal data requires a user ID
- [ ] Test: user A cannot load user B's interview
- [ ] Each interview stores its own instructions, tool list, and model name

### S1-03 API key handling
Key entry box, a cheap test call, and a "forget key" button.
- [ ] Each error in `PLAN.md` shows a message that says what to do next
- [ ] The three kinds of 400 and the two kinds of 429 show different messages
- [ ] Test: a known fake key never appears in logs, the database, or error responses

### S1-04 Topic and difficulty picker
The skill's rules as plain code: 14 topics, skip the last three, medium by
default, easier after 5 or less, harder after two scores of 8+ on mediums. A session
with no recorded difficulty counts as easy.
- [ ] Tests cover no history, fewer than three sessions, a session with no score, and each difficulty rule

### S1-05 Prep: create the hidden plan
Claude writes the plan as structured data and tests its solutions with the code
execution tool. Handles refusals, cut-off replies, replies that don't match the
expected format, and solutions that fail their tests, with one retry.
- [ ] Statement is 80 words or fewer, with no story
- [ ] At least 4 hidden details, each with a fixed answer
- [ ] Task is not in the person's history
- [ ] The reference solution and each coded follow-up agree with their slow versions before the interview starts
- [ ] A plan that still fails after the retry is never used; the page offers to try again
- [ ] The page shows progress while prep runs, and the time it takes is recorded
- [ ] Test: the start response contains the statement and nothing else from the plan

### S1-06 Interview page and editor
React components for the problem, chat, editor with two tabs, and timer, on one screen.
- [ ] Typing in the editor stays smooth while a reply streams or the timer ticks
- [ ] The editor keeps its text, cursor, and undo when the rest of the page updates
- [ ] No autocomplete or AI suggestions; Tab indents by 4 spaces
- [ ] Usable by keyboard and at laptop size

### S1-07 Interviewer chat
Streamed replies using the adapted interviewer instructions, plus one "start
follow-up" tool that is there from the first message.
- [ ] Each message includes elapsed time, and the code if it changed
- [ ] History is only added to, and full replies are stored
- [ ] Token use is recorded, and caching is confirmed from the second message on
- [ ] Interviewer text is shown safely, with no raw HTML
- [ ] A failed request can be retried without losing or repeating a message
- [ ] A refused or cut-off reply shows a clear message, and the interview can continue
- [ ] If the page disconnects during a reply, the server finishes and saves it
- [ ] Test: changing the instructions does not affect an interview already started
- [ ] Starting a follow-up records which one and when

### S1-08 Timer
The server keeps the time, so a refresh can't reset it. The page checks in regularly;
if it goes quiet for about a minute, the server pauses from the last check-in.
- [ ] Time spent paused is excluded from active time
- [ ] Closing the tab or the laptop pauses the interview
- [ ] Warnings at 25 and 40 minutes; ends at 45
- [ ] Tests cover pause, refresh, a closed tab, and ending while a reply is streaming
- [ ] Tests can set the clock, so nothing waits 45 real minutes

### S1-09 Autosave and resume
- [ ] Refreshing brings back the chat, both code tabs, and the right time
- [ ] Coming back after closing the tab asks for the key again, then continues
- [ ] The core solution is saved separately when the "start follow-up" tool is first used, or at the end if it never is

### S1-10 First real interview (You)
Do one full interview.
- [ ] Note the actual cost, how long prep takes, slow moments, and anything unlike a real interviewer
- [ ] Decide what to fix before sprint 2
