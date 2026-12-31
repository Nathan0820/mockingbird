# Sprint 2: reports and history

**Result:** each interview ends with a checked, scored report, and past
weaknesses shape the next interview.

| ID | Ticket | Needs |
|---|---|---|
| S2-01 | Safe code runner | S1-06 |
| S2-02 | Check code after the interview | S2-01, S1-05 |
| S2-03 | Report writer | S2-02 |
| S2-04 | Report page | S2-03 |
| S2-05 | History page | S2-03 |
| S2-06 | Weakness tracking | S2-03, S1-04 |
| S2-07 | Import terminal sessions | S2-05 |
| S2-08 | Five real interviews (**You**) | all |

### S2-01 Safe code runner
Pyodide in a Web Worker inside a sandboxed frame. At the time limit the worker is shut
down; a timer alone can't stop a loop.
- [ ] An endless loop is stopped and the page stays responsive
- [ ] Test: code in the runner cannot read the key or call our server as the user

### S2-02 Check code after the interview
Claude writes a test script from the final code, the transcript, and the plan, and the
browser runs it. The script compares the core and follow-up code with the reference
solution and the slow, simple version.
- [ ] Only possible once the interview has ended
- [ ] Works with any function name, and with linked lists, trees, and classes
- [ ] Does not test inputs the interviewer agreed to rule out in the chat
- [ ] Any answer the problem allows is accepted, not just the reference's
- [ ] The script must pass with the reference solution before the candidate's code is judged; it is rewritten once if it fails
- [ ] If there is still no working script, the report goes ahead, marked "by reading only"
- [ ] Can be rerun after closing the tab
- [ ] If the reference and the simple version disagree, that test is dropped and flagged
- [ ] Results separate wrong answer, crash, too slow, and not attempted

### S2-03 Report writer
One structured request using the transcript, snapshots, and test results. Same
sections as the skill, including optimal solutions for the core and every
follow-up asked.
- [ ] Every score has evidence from the transcript or code
- [ ] A bug claim must match a failed test or be marked "by reading only"
- [ ] An interview ended too early says "insufficient evidence" instead of a score
- [ ] The report can be retried without redoing the interview
- [ ] A refused, cut-off, or badly formatted reply is retried once, then shows a clear message

### S2-04 Report page
Summary first (score, four ratings, top 3), details below.
- [ ] Shows your code next to the optimal solution
- [ ] Downloads as markdown

### S2-05 History page
- [ ] Lists date, title, topic, difficulty, score, and focus areas
- [ ] Unfinished interviews can be resumed with the time that was left, or discarded
- [ ] Interviews that ended without a report can still get one

### S2-06 Weakness tracking
Focus areas from the last three sessions go into prep and the next report.
- [ ] The interviewer probes them without mentioning them
- [ ] The report says improved, repeated, or not tested for each one

### S2-07 Import terminal sessions
A one-time script for the three sessions in the `interviews` folder. The files use
different formats, so the scores, difficulty, and focus areas are typed in by hand
and `feedback.md` is stored as the report. No general file reader.
- [ ] All three sessions appear with scores 7, 8, 7 and readable reports
- [ ] The two older sessions are marked easy
- [ ] The strings session's ratings are shown out of 4, not out of 10
- [ ] Importing twice does not create duplicates
- [ ] The original files are not changed

### S2-08 Five real interviews (You)
**Checkpoint: is this better than the terminal version?**
- [ ] For each: was the score fair, were there unwanted hints, was any claim wrong
- [ ] Decide whether to continue to sprint 3
