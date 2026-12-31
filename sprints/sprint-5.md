# Sprint 5: go live

**Result:** friends can use it from a web address.

I'll ask before anything that costs money, creates an account, or makes the site public.

| ID | Ticket | Needs |
|---|---|---|
| S5-01 | Choose hosting (**You**) | Sprint 4 |
| S5-02 | Package and deploy | S5-01 |
| S5-03 | Live logins (**You**) | S5-02 |
| S5-04 | Backups | S5-02 |
| S5-05 | Error alerts and limits | S5-02 |
| S5-06 | Trial with one friend (**You**) | S5-03 to S5-05 |
| S5-07 | Invite the rest (**You**) | S5-06 |

### S5-01 Choose hosting (You)
I'll compare a few hosts on current price, storage that survives restarts,
streaming support, and region.
- [ ] Host, region, and web address chosen

### S5-02 Package and deploy
One Docker container with the server and the built React page.
- [ ] Always uses HTTPS
- [ ] Data survives a restart and a new version
- [ ] Your laptop's database, with your history, is copied to the live site before anyone else signs in
- [ ] Going back to the previous version is written down and tested
- [ ] A long streamed reply works on the live site

### S5-03 Live logins (You)
Add the live address to Google, and register a second GitHub app for it.
- [ ] Both logins work on the live site
- [ ] You see your full history there, including the three imported sessions
- [ ] Live secrets differ from local ones

### S5-04 Backups
- [ ] Daily, stored away from the server, deleted after a set time
- [ ] A restore has been done once, not just planned

### S5-05 Error alerts and limits
- [ ] You get an alert when the site is down or errors rise
- [ ] Alerts and logs contain no keys, chat, or code
- [ ] Limits on requests and message size per person

### S5-06 Trial with one friend (You)
- [ ] They get from invitation to report without your help
- [ ] Fix whatever confused them

### S5-07 Invite the rest (You)
- [ ] 3 to 5 friends added
- [ ] After two weeks, decide what is next: voice, more people, or leave it as is
