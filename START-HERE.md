# START HERE: index of the notes (soundClaudio)

One page to open first. It says which note to read, in which order, and which are only history.
Last checked 2026-12-24 against the files' dates and first lines (**confirmed**); "status" is my reading of each note (**inferred**).

## Read in this order
1. `CLAUDE.md`: rules and the dated "Current state" list (the newest line is at the bottom).
2. `DECISIONS.md`: what was decided and why. It wins over every older note.
3. The note for what you are about to do (table below).

## Which note for which job
| Job | Read | Status |
|---|---|---|
| **Layouts, one Collection, queue, order subject** (2026-12-26): what is live, what to test, way back | `HANDOFF-2026-12-26-layouts.md` | **current, read first** |
| **Looks, demo copy, missing players**: where the work stands | `HANDOFF-2026-12-24-looks-demo-players.md` | current |
| What the "ux" session left: next release (mail fixes, new design), home page request, group buying idea, broken git refs | `HANDOFF-2026-12-24-ux.md` | **current** |
| **Anything design related**: pages, names, logos, images, install flow, order of design work | `UX-REVIEW.md` (tokens: `labClaudio/DESIGN.md`) | **source of truth** (Marco, 2026-12-24) |
| **The new look**: stages, where the code is, how to release it | `docs/PLAN-new-look.md` | **current**, all stages built and live; no app release |
| What is being built next: 0.3.1 and after, with agent and model per task | `docs/PLAN-0.3.1.md` | **current**, Stage A approved |
| Bugs and numbers behind it (labels, shelves, inbox) | `REVIEW.md` | current; its selling points are not in scope |
| labClaudio 0.3.0 release, what is left (iCloud build gotcha, Pillow 0.3.1, UX items, Juno check) | `HANDOFF-2026-12-24-release-0.3.0.md` | **current** (newest, 2026-12-24 evening) |
| Tracker migration (Apps Script -> Python), steps 4-6, what is left | `HANDOFF-2026-12-24-totali.md`, then `migration.md` (19-step plan, untracked) | **current** |
| Claudiorg digital column, Bandcamp cart, tracker deploy @20, v0.2.0 candidate | `HANDOFF-2026-12-24-main.md` | current for those topics |
| Phone page, QR scan page (worker `djadmin-scan` not deployed), website restyle | `HANDOFF-iphone-session.md` | current for those topics |
| Merge of the two sessions above, first look at everything | `HANDOFF-next-session.md` | older summary (02:10); superseded by the two notes above where they differ |
| Folder move and rename of 2026-12-18 (repos, venvs, LaunchAgent) | `HANDOFF-posizione-session.md`, `HANDOFF.md` | **history**: the move is done; read only to understand paths and 100x risks |
| What soundClaudio is, for a new user: website, Mac app, what each tab does | `README.md` | **current**, for non-technical readers |
| Install from source, repositories, submodules | `docs/DEVELOPERS.md` | current |
| How to run, test or publish anything: commands, versions, ports | `docs/RUN.md` | **current** |
| **A demo copy of the app for a friend**: build it, what is in it and what is off | `docs/RUN.md`, "A demo copy for a friend" | **current** |
| **The shared read-only site** (friends see the collection) | `viewer/README.md`, `docs/PLAN-sharing.md` | live, public |
| The page `/get` (newest release + README) | `download/getpage.py` (top comment), `viewer/README.md` | part of the shared site |

## Files that are local only
`HANDOFF*.md` are git-ignored in this repo on purpose, so they exist on this Mac only. `START-HERE.md`, `CLAUDE.md`, `DECISIONS.md` are tracked.

## Keeping it short
When a session ends: add or replace ONE handoff note, change its row here, and add one dated line to CLAUDE.md (when its "Current state" list passes about 6 entries, move the oldest to `docs/state-log.md`). Do not add a second index.
