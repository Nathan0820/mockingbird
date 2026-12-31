# Sprint 4: login and privacy

**Result:** people sign in with Google or GitHub and see only their own history.

| ID | Ticket | Needs |
|---|---|---|
| S4-01 | Register with Google and GitHub (**You**) | - |
| S4-02 | Google login | S4-01 |
| S4-03 | GitHub login | S4-01 |
| S4-04 | Approved list | S4-02 |
| S4-05 | Delete my data | S4-02 |
| S4-06 | Privacy page | S4-05 |
| S4-07 | Security review | all |

### S4-01 Register with Google and GitHub (You)
I'll write exact steps with the addresses to paste. Secrets go in a local
settings file that git ignores, never in chat.
- [ ] Both local logins have an ID and secret
- [ ] Friends have already said whether they will set up API billing (`PLAN.md`, decision 1); if not, change this sprint first

### S4-02 Google login
- [ ] Asks only for name and email
- [ ] Uses only an email Google marks as verified
- [ ] Sign out works, and sessions expire
- [ ] Your existing local history moves to your real account

### S4-03 GitHub login
- [ ] Uses only an email GitHub marks as verified
- [ ] Same verified email as Google opens the same history
- [ ] Test: an unverified email, from Google or GitHub, cannot open someone else's history

### S4-04 Approved list
- [ ] Anyone not listed sees a polite message, and nothing is stored about them
- [ ] Removing someone ends their access right away

### S4-05 Delete my data
- [ ] Removes everything in the live database after a confirmation
- [ ] Says how long backups keep a copy

### S4-06 Privacy page
Plain words: what is stored, that chat and code go to Claude, that Anthropic
keeps API data for 30 days, that the owner can read the database, and how keys
are handled.
- [ ] Linked from the sign-in and key entry screens
- [ ] Shows how to make a key for one workspace with an expiry date, and how to set a spending limit on the workspace or organization (keys have no limit of their own)

### S4-07 Security review
- [ ] Every address on the server is tested signed out and as the wrong person
- [ ] Requests from other websites are rejected
- [ ] The temporary login cannot be turned on outside local mode
- [ ] Browser security rules (CSP) are on, and the code runner still works
