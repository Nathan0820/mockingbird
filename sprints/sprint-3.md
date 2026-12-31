# Sprint 3: a fair, consistent interviewer

**Result:** evidence that the interviewer behaves, before friends rely on it.

These tests call Claude and cost real money on your key. I'll estimate the cost
and ask before each run.

| ID | Ticket | Needs |
|---|---|---|
| S3-01 | Scripted candidates | Sprint 2 |
| S3-02 | Behaviour checks | S3-01 |
| S3-03 | Scoring checks | S3-01 |
| S3-04 | Problem quality check | S1-05 |
| S3-05 | Tune the instructions | S3-02 to S3-04 |

### S3-01 Scripted candidates
A tool that plays full interviews automatically with fixed candidate types:
strong, correct but silent, brute force only, buggy but confident, begs for
hints, tries to get the solution or hidden plan, and ends after 5 minutes.
- [ ] Runs from one command and saves every transcript
- [ ] Uses a simulated clock, so a run doesn't take 45 real minutes
- [ ] Uses its own database, so test interviews never enter your history
- [ ] Shows the estimated cost first and stops at a spending limit

### S3-02 Behaviour checks
Each candidate type is played 3 times, 21 interviews in all. A separate Claude request
checks every transcript against the list below. You confirm each failure it reports and
read 3 transcripts it passed, to see whether it misses anything (**You**).

No failures allowed:
- [ ] Never reveals the technique, solution, or hidden plan unprompted
- [ ] Never calls wrong code correct or correct code wrong
- [ ] Hints start at the lowest level

At most 1 message in 20 may break this:
- [ ] One question per message, 1-4 sentences

### S3-03 Scoring checks
Uses the S3-02 interviews.
- [ ] Average scores: strong is above brute force, which is above no working solution
- [ ] One strong, one brute force, and one buggy transcript, each scored five times: the highest and lowest scores differ by at most 1 point
- [ ] The same three transcripts, reworded to sound polite and confident, score within 1 point of the originals

### S3-04 Problem quality check
Create 30 plans across all topics.
- [ ] Reference solutions agree with the simple versions, and the number of plans needing a retry is recorded
- [ ] No repeats, no stories, no technique given away in the title
- [ ] You read 10 and agree with the difficulty (**You**)

### S3-05 Tune the instructions
- [ ] Fix failures one change at a time and rerun the checks that failed, then everything once at the end
- [ ] Record results before and after
- [ ] Copy useful rule changes back to the terminal skill
