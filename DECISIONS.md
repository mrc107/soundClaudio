# DECISIONS — soundClaudio

## 2026-12-18 — Parent folder location
**Decided:** `~/Documents/GitHub/soundClaudio` holds labClaudio (labels), trackClaudio (djAdmin) and, later, crateClaudio (shelving).
**Why:** Marco's choice: keep it next to the other GitHub clones.
**Rejected:** `~/soundClaudio`, which the plan recommended because it is outside iCloud.
**Known risk:** iCloud syncs `~/Documents`. It has already caused "file only in the cloud" errors (Errno 11, dataless files) for the labels app.
Mitigations to keep in mind:
- keep `.venv`, `node_modules` and big data out of sync where possible;
- if errors come back, a folder whose name ends in `.nosync` is skipped by iCloud.
**Status:** folder created, nothing moved yet.

## 2026-12-15 — djAdmin and labels stay separate
Two repos (mrc107/djAdmin, mrc107/djadmin-labels). Labels is standalone and exposes api 1 (`/ping`, `/make`, …) for djAdmin. Breaking changes mean api 2.

## 2026-12-18 — Decisions from session "Posizione app djAdmin-labels" (details: HANDOFF-posizione-session.md)
- **soundClaudio is also the master website.** The djAdmin website (worker `djadmin`: `site/`, `worker/`, `wrangler.jsonc`) moves into its own soundClaudio repo, the hub that opens each app. The sub-repos attach as git submodules. **Why:** Marco wants one site from which every app is called.
- **crateClaudio is a web page on soundClaudio**, not a local app and not a monorepo with labClaudio. Only printing and BPM recording/saving call labClaudio on the Mac. **Why:** browsing needs only data; the printer, audio and local files exist only on the Mac. This supersedes the earlier "monorepo for lab+crate" recommendation.
- **GitHub:** rename djAdmin → trackClaudio and djadmin-labels → labClaudio; create private soundClaudio and crateClaudio. Not executed yet. **Why it's safe:** the Cloudflare build is bound to the repo id, not the name.
- **Nothing visible changes during the restructure.** Worker name `djadmin`, its URL and Access login, `/ping` app id `djadmin-labels`, port 8766 and LaunchAgent label all stay. **Why:** Marco asked for "100% sure nothing breaks"; renames come later as separate steps.
- **Deploy from the Mac (`wrangler deploy`) during the move** (recommended, waiting for Marco's explicit yes). **Why:** `cf` cannot point the existing build at another repo without recreating it, which would mean re-entering the secrets.
- **Spelling:** soundClaudio, trackClaudio, labClaudio, crateClaudio, always with a C.

## 2026-12-18 — Main session for soundClaudio
**Decided:** session `7fe50701-aef1-4b6a-8474-10fc98301049` (tagged project `soundClaudio`, section `main`) is the session that carries the reorganisation forward. Resume with `cd ~ && claude --resume 7fe50701-aef1-4b6a-8474-10fc98301049`, or through `cs`.
**Why:** Marco has two earlier sessions on the same work: `60e0731c` "Posizione app" and `78b1fe6e` "Shelving". Both wrote their handoffs here (HANDOFF-posizione-session.md and HANDOFF.md) and should be closed, so that only one session changes files.

## 2026-12-18 — Releases not in the Discogs collection (e.g. 38888133)
**Decided (Marco):** a release ID typed on the Arrivals page that is not in the Discogs collection is **not** added to Discogs.
- The app goes straight to making the label from the release data.
- The BPM check runs as usual: if every BPM is already known it says so, then makes the label.
**Why:** Marco wants labels before (or without) adding the record to his collection.
**Status:** not implemented.
- Today such a release gives 0 track rows: `rows_for_ids` and `cmd_run` only use collection instances.
- `/missing` returns it as `unknown`, which `app.html` ignores, so the page falsely says "all BPMs found", then "No PDF".

## 2026-12-18 — BPM by microphone is not accurate enough (proposal, not decided)
**Test (Marco):** two records played at 117 and 107 BPM. The mic analysis gave 123 (+5%) and 124 (+16%, the louder one).
**Proposal:** tap tempo (button or space bar) replaces recording as the main way to capture a BPM. Waiting for Marco's OK.

## 2026-12-18 — Reorganisation executed (pre-approved by Marco: renames, new repos, pushes after review, hub deploy, old build off)
- GitHub repos are now **mrc107/trackClaudio** (was djAdmin) and **mrc107/labClaudio** (was djadmin-labels). GitHub redirects the old names. New private **mrc107/soundClaudio** (hub) and **mrc107/crateClaudio**.
- **The website is deployed from the hub**: `npx wrangler deploy` in `~/Documents/GitHub/soundClaudio`, same worker `djadmin`, URL and Access login. Push-to-deploy (a GitHub Action, or Workers Builds on the hub repo) is a later step.
- **The old Workers build on trackClaudio is off** (auto-build and previews). trackClaudio no longer contains the site. **Why:** two deploy sources for one worker would overwrite each other.
- **Python environments** live in `~/Library/Application Support/labClaudio/venvs` (`venvs.py`). **Why:** iCloud offloaded and renamed them.
- **The Discogs token** is in the macOS Keychain, not in `~/.zshrc`.

## 2026-12-19 — Tap tempo and the BPM trust order (Marco: option a)
**Decided:**
- Tap tempo replaces mic recording as the main way to capture a BPM. The mic stays behind an "experimental" link.
- New order of trust (`bpm_store.RANK`): checked 8 › rekordbox 7 › beatport 5 › **tap 4** = deejay 4 › **mic 3** = manual 3 › field 2 › musicbrainz 1.
**Why:** Marco's test showed the mic off by 5–16% (123 for 117, 124 for 107). A Beatport, Rekordbox or corrected value must always beat a tap, and old mic values must be replaceable.
**Status:** not implemented (task 6).
