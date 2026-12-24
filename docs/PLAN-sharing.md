# Sharing soundClaudio with friends (fewer than 10)

**Goal:** each friend gets one or more of three switches. Nobody can change your data.
- **See my collection:** your records, shelf positions and players, read-only. Works when your Mac is off.
- **Own space:** their own Discogs, shelves, BPMs and labels, in a private copy of the app.
- **My Ultrasuoni news:** releases, covers, shop links and previews, with an "Ask Marco" button.

**Never shared:** your emails, orders, totals, choices, settings, Discogs token, Rekordbox details.
**Friends with a Mac** can use the 0.3.1 app for their own data; own spaces are for the 2 or more without one.

## Stage A: read-only collection site (first)
1. **Allowed fields** (coder agent, tests first): artist, title, label, catalogue number, year, styles, BPM per track, shelf position, cover, player links. An unknown field stops the publish.
2. **Missing links and covers** (coder agent): about 1,500 records have 36 saved player links and 313 covers. A slow, resumable job fills the gaps: dry run, then 20 records, then the rest.
3. **Pages** (coder agent): collection and shelves with search and filters, current teal look, phone-friendly. Players load only on press: Bandcamp first, YouTube as fallback.
4. **Login and worker** (coder agent): a new worker, separate from `djadmin` and `djadmin-scan`. Every request needs a valid login. A small list holds each friend's switches, checked on the server.
5. **Publish command** (coder agent): dry run by default, shows what changes, keeps the previous copy for rollback.
6. **Security review** (code-reviewer agent): no login, expired login, wrong switch, write requests, a private field added on purpose.
7. **Local preview:** you check the pages and exported data.

## Stage B: own spaces
8. **Design** (Plan agent): login, one data folder per friend, features to hide.
9. **Hosted mode** (coder agent, tests first): accepts your domain, checks the login on every request. Your Mac app keeps working as now.
10. **Packaging** (system-automator agent): one container per friend that sees only that friend's folder, plus a nightly backup.
11. **Security check** (code-reviewer agent): friend A can't reach friend B's data or token, or your files.
12. **Trial on this Mac:** two made-up users, memory measured, one backup restored.

## Stage C: Ultrasuoni news and requests
13. **Before starting:** your settings, Gmail and Sheet data move into the new tracker (it is empty today), and Claudio agrees to the news being shared.
14. **News feed** (coder agent): published from your Mac with its own allowed-field list. Want/skip choices stay in the friend's space, so this switch needs an own space.
15. **"Ask Marco" button** (coder agent, tests first): opens the friend's own mail app, addressed to you.
    - Subject: `NAME[Artist]-[Title]`, the format the tracker already reads. Body: `ordino - <shop link>`.
    - NAME is one word, letters A-Z only, unique per friend. Square brackets in artist or title are replaced, so your tracker can read it.
    - The friend can edit it before sending. The app says "request opened", never "ordered".
    - A "Copy request" button covers computers with no mail app.
    - You confirm and forward to Ultrasuoni yourself. Nothing goes to the shop automatically.
16. **Test:** the tracker reads each generated subject correctly; try it on an iPhone and a Windows PC.

## Your separate yes is needed for
- Creating the worker, storage, domain and login; publishing; inviting each friend; any push or release.

## Good to know
- **Cost:** the domain only, while own spaces run on your Mac (it must be awake). A small server is about €6 a month plus VAT if that gets annoying.
- **Main unknowns:** player coverage, memory per own space, how many news items have a clean artist and title.
- **Breaks first at 100x:** you, handling requests and switches by hand.
- **Confidence:** 85%. To reach 100%: steps 6, 11 and 16 pass, and Claudio agrees.

## Changes since the plan was approved (2026-12-24)
- The site is the app's own Shelves page without edit controls, not a new design (see `DECISIONS.md` and `viewer/README.md`).
- No publish key and no storage to fill: a new copy goes online only with a deploy.
- **One review at the end** (Marco), not one per step. It must happen before anything goes online. The first review (morning of 2026-12-24) covered the login worker and exporter; the replaced page was reviewed before the first deploy, the new Shelves layout before the second. The fixes after each review were tested, not reviewed again.
- **Domain:** Marco bought `uovo.cc` (2026-12-24). The read-only site is planned at `soundclaudio.uovo.cc`; own spaces later at `<name>.uovo.cc`.
- **Access application for `soundclaudio.uovo.cc`:** created by Marco 2026-12-24. POLICY_AUD, TEAM_DOMAIN and FRIENDS are saved as Cloudflare secrets.
- **Address friends get:** `soundclaudio.uovo.cc/collection` (Marco). The Access application must keep an EMPTY path, so the login covers the page files and data too. Test version online since 2026-12-24, Marco only.
