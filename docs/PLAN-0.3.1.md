# Plan: 0.3.1 and what follows

**Progress 2026-12-24: 0.3.1 is merged, pushed and public (10 files, fingerprints compared); the service on this Mac runs it. Still open: test print, clean-user checklist, Juno check. B2, B3, B4 for the app (names, five tabs, line icons) and B10 (safer publishing) are done and reviewed on branch `names-tabs` in `~/coding/soundclaudio-031`, local only, waiting for Marco to look; preview data in `~/coding/soundclaudio-preview`.**

2026-12-24. Made with the Plan agent, key claims checked in the code by the main session ("ux"). **Status: Stage A approved by Marco 2026-12-24 (local commits only). One review in total, tests once per group.**
Design questions: `UX-REVIEW.md` decides. Bugs and numbers: `REVIEW.md`. Handoff covered: `HANDOFF-2026-12-24-release-0.3.0.md`.
Paths are inside `labClaudio/` unless they start with `site/` or `tests/`.

## Which model does what

| Model | Used for | Why |
|---|---|---|
| **Haiku** | One-line fixes, text swaps, renumbering, guides | The answer is already written in the task |
| **Sonnet** | Building a task with clear files, change and test (`coder` is set to Sonnet) | Good enough with a precise spec, and costs much less than Opus |
| **Opus** | BPM rules, proof that labels print the same, code review, design of the big page changes, merging | A mistake here reaches printed labels or customers |
| Fable | not used | No task needs it |

`code-reviewer` and `system-automator` have no model of their own and would run on Opus, so the model is set for each call.
If Sonnet fails a task twice, that task moves up to Opus. One review in total, at the end of Stage A (Marco).

## How the work is kept safe
- Work happens in a separate copy, `~/coding/soundclaudio-031` (git worktree, branch `release-0.3.1`). The live service reads its pages from the normal folder on every request, and iCloud breaks app signing.
- Test first, then the change. Tests run once per group of changes (Marco).
- Nobody but the main session commits. Nothing is pushed, published, deployed or restarted without Marco's yes.

## Stage A: 0.3.1

| # | Task | Files | Test first | Agent, model |
|---|---|---|---|---|
| A1 | Show the Discogs save messages; fix the oval BPM dots; readable text on teal | `app.html:54-55,94,162,223,288`. Remove both old `.notes` rules, or an empty box appears | `test_wf2_ui.py` | coder, Sonnet |
| A2 | Hidden things stay hidden: no owner shelves for new users, no early "Add them" or "Back" | `[hidden]{display:none!important}` in `sound.css`, `app.html`, `setup.html`; `labels_server.py:380` also refuses the owner layout to a new user | `test_shelf_review_fixes.py` | coder, Sonnet |
| A3 | "Connect Discogs first" with a button, instead of programmer text | `labels_server.py:1175-1190` through `plain_error`; `app.html:378,390,575` | `test_setup_errors_reach_page.py` | coder, Sonnet |
| A4 | Filter counts and "Shelf order" cover the whole collection | `app.html:337,859-860` call `loadAll()`; show "…" until loaded | `test_collection_all.py` | coder, Sonnet |
| A5 | News boxes line up with the list | `tracker/tracker.html:132,142,242` | `news-orders.test.cjs` | coder, Haiku |
| A6 | Tempo check stops giving wrong advice. For Drum n Bass, Jungle and Dubstep both half and double pass; the built-in style tempo also passes (Hip Hop 92, Downtempo 92). Printed numbers do not change | `tempo_profile.py` `check()`, `arrivals.py:891-901` | `test_tempo_profile.py`: 174 and 87 pass, House at 62 is still flagged, `fold()` unchanged | main session, Opus |
| A7 | App icon from the record mark, also while running | `build_mac_app.py:75-89,262`, `main.py:165`, new `macapp/soundClaudio.icns` | `test_build_mac_app.py` | system-automator, Sonnet |
| A8 | Builds go to one folder outside iCloud | `build_app.py:132`, `build_package.py:155`, `build_mac_app.py:300`, `make_release.py:147`, `make_hotfix.py:136` | `test_make_release.py` | system-automator, Sonnet |
| A9 | Pillow 13.0.0, reportlab 5.1.3, fonttools 4.69.1 (security) | `legacy/requirements.txt:3-5` | `test_legacy.py`: same versions as the Docker list | coder, Sonnet; label proof: main session, Opus |
| A10 | Correct "nothing leaves your computer" in the README; renumber the checklist (24-35 appear twice); version 0.3.1 | `README.md:5`, `docs/app-acceptance.md`, `VERSION` | existing version test | coder, Haiku |

**Order:** four lanes that share no files: A1 > A2 > A3 > A4, then A5 | A6 | A7 > A8 | A9. A10 last.
**Review (`code-reviewer`, Opus):** one, over all of A1-A10, before the commits.
**Screen check (main session):** new user and copied data, light and dark, desktop and phone, on spare ports.

### Proof that labels do not change (A9)
1. Old side: the 0.3.0 build in `~/Library/Caches/soundClaudio-release-0.3.0`. New side: the 0.3.1 build.
2. Same input for both: the 9 made-up records and about 100 real ones (accents, Japanese, 33/45, no BPM), kept outside the repo.
3. Both label sizes, both label types, plus the merged PDF, turned into 300 dpi pictures. **Pass: same pages and no different pixel.**
4. Label-store, print and QR tests run with the new libraries, none skipped. (The service's Python has no reportlab, so they are skipped there today.)
5. Marco prints one old and one new label per size and scans the QR.

If pixels differ, keep reportlab 4.2.5 (no open alert) and test again. One medium Pillow alert has no fix yet and stays open.

### Release, with Marco's part marked
1. Merge, full test suite.
2. **Marco OK:** push labClaudio-dev.
3. Build, label proof. **Marco:** test print.
4. **Marco:** checklist on a clean Mac user, and the Juno check.
5. **Marco** types 0.3.1 in `make_release.py --publish`.
6. Check: 10 files, not a draft, checksums match.
7. **Marco OK:** push the hub. **Marco OK:** restart the service on this Mac.

## Stage B: after 0.3.1, in the order of UX-REVIEW section 6

| # | Task | Agent, model | Needs from Marco |
|---|---|---|---|
| B1 | Phone page width: `flex-wrap:wrap` in `site/index.html:86`, `arrivals.html:17`, `totals.html:17` | coder, Haiku | OK to deploy; can go before 0.3.1 |
| B2 | New names everywhere users read (section 3), including "Add BPMs" | screens: coder, Sonnet; guides: coder, Haiku; final read: main, Opus | |
| B3 | One navigation row with five tabs; save the print queue first | coder, Sonnet | |
| B4 | Line icons instead of emoji, app and website | coder, Sonnet | |
| B5 | Hub cards: new names, logo, larger, whole card clickable | coder, Sonnet | OK on captions; OK to deploy |
| B6 | Look at Orders, dark and light, button sizes, leftover "Source" buttons | main, Opus (looks); coder, Sonnet (fixes) | |
| B7 | Images: how to read your label, the two sizes, setup pictures | main, Opus | Photo of a label on a sleeve |
| B8 | One Settings page, Shops off by default, start page with three numbers | design: main, Opus; build: coder, Sonnet | OK on the sketch |
| B9 | Merge the two record lists | design: Plan agent, Opus; build: coder, Sonnet | OK on the sketch |
| B10 | Safer publishing: draft, retry the upload, check 10 files, then public | system-automator, Sonnet | |
| B11 | Website header that stays the same between pages (U1) | coder, Sonnet | Must music keep playing when you change page? OK to deploy |

## Stage C: needs a decision first
- Discogs sign-in, disk image, signed app: pay the Apple fee?
- Which tempo to print for Drum n Bass: 174, 87, or as measured?
- newsdistribution clips: one release link that opens without a login.
- Autoplay for YouTube and SoundCloud: worth it?
- Tracker data off Google: `migration.md`.
- Dropped unless Marco objects: the GitHub rename to claudiOrg, and splitting shelving into its own app. Both go against one app with five tabs.

## What breaks first at 100x
Loading the whole collection takes about a second per 100 records, and A4 does it more often: 150,000 records would take about 25 minutes (inferred).
