# soundClaudio — living CLAUDE.md

Parent of three products, plus (planned) the hub website:
- **labClaudio**: labels app, `labClaudio/` (repo mrc107/labClaudio, renamed from djadmin-labels; old path `~/Documents/labels` is a symlink; LaunchAgent `local.djadmin.labels`, port 8766).
- **trackClaudio**: djAdmin / Ultrasuoni tracker backend, `trackClaudio/` (repo mrc107/trackClaudio, renamed from djAdmin; Apps Script via `deploy-tracker`; old path `~/coding/ultrasuoni-tracker` is a symlink). The website moved to the hub.
- **crateClaudio**: shelving, `crateClaudio/` (repo mrc107/crateClaudio, README only). Planned as a web page on the hub; today it is the Shelves page inside labClaudio.
- **soundClaudio** (this folder) **is the hub repo** (github.com/mrc107/soundClaudio, private): the website `site/` + worker `worker/` + `wrangler.jsonc` (deployed as worker `djadmin`, same URL), with labClaudio, trackClaudio and crateClaudio as git submodules.

Spelling: always with a C (soundClaudio, labClaudio, trackClaudio, crateClaudio).

## Read at the start of every session
1. `DECISIONS.md`: what was decided and why. It wins over older notes.
2. `HANDOFF-posizione-session.md`: newest handoff, task list §4, open questions §5.
3. `HANDOFF.md`: facts and file:line paths for the move, 100x risks, agent scores.
4. For labels work: `~/Documents/labels/HANDOFF.md` and `~/Documents/labels/CLAUDE.md`.

The main session is `7fe50701-aef1-4b6a-8474-10fc98301049` ("soundClaudio main").

## Working rules (Marco)
- **Code/data changes or more than one task:** split the work with the Plan agent, show numbered tasks (agents, skills or tools for each, and why), and wait for Marco's OK.
- **Doc-only edits** (CLAUDE.md, HANDOFF, DECISIONS, README, memory) are pre-approved.
- **Outward-facing actions** (GitHub renames or new repos, Cloudflare changes, deploys, pushes) need an explicit yes each time.
- **Quality bar:**
  - tests first, and code-reviewer before every commit;
  - a timestamped backup before writing data, plus atomic writes and a dry run;
  - archive instead of delete.
- **Every answer:**
  - starts with a one-line Result;
  - gives a confidence % and what it would take to reach 100%;
  - says what breaks first at 100x;
  - ends with an 80/20 block (done / in work / next);
  - marks claims confirmed or inferred.
- **Cloudflare:** deploy the site from this folder with `npx wrangler deploy` (worker `djadmin`); `cf` only for build settings. The old Workers build on trackClaudio has auto-build and previews **off**; do not turn it back on.
- **Submodules:** work and commit inside the child, then here `git add <child> && git commit -m "bump <child>"`. Never run `git submodule absorbgitdirs` or `git submodule update` on labClaudio (worktrees, live service).
- **Before moving any folder:** check that no other Claude session is working on the same folders.

## Current state (update as it changes)
- 2026-12-18 17:20, checked:
  - The labels service (pid 29997) started at 16:53, after the 16:37 commits, so it runs the new code.
  - `/ping` responds: api 1, version 0.1.4.
  - The end-to-end Discogs BPM save is **not tested yet**.
- `~/.zshrc:236` exports `DISCOGS_PERSONAL_ACCESS_TOKEN` in plain text (confirmed; value not shown). Move it to the Keychain.
- Not a git repo yet (phase 3 / hub).
- 2026-12-18 17:16: **Phase 0 done.** Backups are in `~/Backups/soundClaudio_20261218_phase0`, outside iCloud: tars of labels (without `.venv`; all 2,238 iCloud-only files sit inside `.venv`) and tracker, verified by file count and `cmp`; git bundles (verified); the plist; `.zshrc` and `aliases.md` copies; HEADs in `state.txt`.
- 2026-12-18 18:20: **Phase 1 done (local only).**
  - trackClaudio and labClaudio were moved here with `mv -n`. Symlinks at `~/coding/ultrasuoni-tracker` and `~/Documents/labels`; remove them around 2027-01-01.
  - All 6 labClaudio worktrees were repaired.
  - The app venv was rebuilt as `arrivals/.venv.nosync`, with `.venv` a symlink to it. iCloud had offloaded 2,238 files of the old venv, the likely cause of the Errno 11 errors. The old venv is kept as `arrivals/.venv.old`.
  - The LaunchAgent was re-rendered by `setup.sh --apply --service`; the previous plist is kept as `.bak_20261218_181925`.
  - The service runs from the new path: `/ping` ok, `/shelves` 200, pytest 46 passed / 1 skipped.
  - `deploy-tracker` (`~/.zshrc:240`) and `aliases.md:35` point to trackClaudio.
  - Todo: git-ignore the `arrivals/.venv` symlink (`.venv/` matches only directories), check a Docker render, run the end-to-end Discogs BPM test.
- 2026-12-18 18:40, **correction to the venv note above:**
  - iCloud renamed the `arrivals/.venv` symlink to `arrivals/.venv 2`, probably as a name conflict with the old `.venv` while syncing.
  - At 18:19 `setup.sh --apply` found no `.venv` and built a fresh, complete one, so the service runs from a **real `arrivals/.venv` folder inside iCloud** again. 0 files offloaded so far, but it can happen again.
  - `.venv.nosync` is unused; `.venv 2` (a stray symlink) and `.venv.old` are left in place for now.
  - **Lesson:** don't use symlinks inside iCloud folders. The fix for the venv is still open: keep it fully outside iCloud, which needs a plist template change and Marco's OK.
  - Task 1 done: `.gitignore` line 2 `.venv/` changed to `.venv*`, so every venv variant is ignored. Not committed.
- 2026-12-18 19:05: **Venv plan A done.**
  - Environments are in `~/Library/Application Support/labClaudio/venvs/{arrivals,bpm-listen}`, located through `labClaudio/venvs.py` (tests in `arrivals/tests/test_venvs.py`). `setup.sh` builds them and fills the `__VENV__` placeholder in the plist template.
  - The service runs from the new Python. Checked: `/ping`, `/shelves` 200, a synthetic 120 BPM clip gives 119.9 through `/bpm/analyze`, `doctor.py` all ✓, pytest 69 passed / 1 skipped, and a second `setup.sh` run says "up to date".
  - The old venvs (incl. `.venv 2`, `.venv.old`, `.venv.nosync`) were archived to `~/Backups/soundClaudio_20261218_phase0/venvs-archived/`.
  - Reviewed by code-reviewer; fixes applied: exec bits, the archive note, refusing `# & \` in paths.
  - Not committed. The GUI installer (`installer/gui/engine.py`) still uses `arrivals/.venv`: follow-up.
- 2026-12-18 19:40: **Reorganisation waves 1 to 3 done** (workflow `wf_0b47b544-870` plus wave 3 by the main session).
  - labClaudio: `b613c54` (unknown-ID warning), `7adcccb` (installer default `~/labClaudio` and the repoint guard).
    - 5 merged worktrees removed. `labels-zero-margins` kept: unmerged WIP `c6d442a`.
    - `~/djadmin-labels` archived to `~/Backups/soundClaudio_20261218_prewave/archived/`.
  - GitHub: renamed to trackClaudio and labClaudio; soundClaudio and crateClaudio created. The old clone is `~/Documents/GitHub/djAdmin.archived-20261218`.
  - The Discogs token is in the Keychain (service `discogs-personal-access-token`). `~/.zshrc` reads it from there; 8 backup copies redacted.
    - `~/.zsh_history` still holds it 8 times (Marco to decide); consider rotating it.
  - Hub `0be4a1d`: site and worker history (15 commits), `site/hub.html`, submodules.
  - Deployed from the hub: version `cbfb7ddb` (previous `aac2f8ab`, for `wrangler rollback`).
    - Smoke test: all pages 302 to Access as before; secrets API_KEY, POLICY_AUD, TEAM_DOMAIN present.
  - Old Workers build: `auto_build_enabled=false`, `previews_enabled=false`.
  - trackClaudio `b186eac`: removed site/, worker/, wrangler.jsonc and tests/worker.test.js. CI green. The push triggered no Cloudflare deploy (still `cbfb7ddb`).
  - Still open:
    - Marco: Access login check of `/` and `/hub.html`, one real print, the 38888133 browser check.
    - Low fixes: stub launchctl in `test_gui.py`; unknown-ID warning when mixed with missing BPMs; `/ping` CORS for the live site so `hub.html` can show the version; GUI installer repoint dialog and venv outside iCloud.
- 2026-12-19 18:45: **Tasks 3, 4, 6 and F1–F3 done, reviewed, pushed.**
  - labClaudio `57e7a4e` (labels for releases outside the collection), `4a2f7a8` (tap tempo; trust order beatport 5 > tap 4 > mic 3 = manual 3), `89bc52b` (whole-collection search via `/api/collection/all` + cache `arrivals/collection_cache.json`; run log; cmd_run and GUI tests). Hub `7cb4aa4` (beginner README), `f4639ca` (bump).
  - Hub site redeployed by Marco's request: version `cb649c3c` (no file changes; rollback `cbfb7ddb`).
  - Uncommitted on purpose: `arrivals/bpm_overrides.csv` (+1 row 38462709 A2 66 checked) and `shelf/shelf_plan.csv`: Marco's data. `HANDOFF.md`, `oneoff/` in labClaudio: not ours.
  - Open for Marco: tap accuracy test (5 records Rekordbox knows), checks C1–C3, decisions D1–D3, new installer release v0.1.5 (Releases still at v0.1.4), F4–F8.
  - 2026-12-19 19:05: **labClaudio v0.1.5 released** (tag at `421a4b6`): 3 zips + sha256 on the Releases page; package now includes `venvs.py` (was missing, new test guards it). Service reports 0.1.5.
- 2026-12-19 20:30: **T1–T6 built, reviewed (workflow wf_01ee61cf-4f9: 3 builders, 2 reviewers, 1 fixer), browser-checked; NOT committed.**
  - labClaudio uncommitted: add-to-Discogs at the end (`collect`, `/collection/add`, `/collection/outside`), BPM editor (`/bpm/tracks`), `arrivals/tempo_profile.py` (+ `/bpm/check`, `/bpm/guide`), tap-page player + tracklist + space-bar bar. pytest 163 passed / 1 skipped.
  - Decision taken after measuring: learned tempos only STOP a fold, never start one (a learned fold changed 391 printed BPMs, e.g. Rekordbox Dub 64 -> 128). Now 9 rows differ from the old rule, all keeps.
  - Service restarted on the new code (still reports 0.1.5). Next: code-reviewer on the last delta, commit/push, hub bump, v0.1.6 (Marco's yes).
- 2026-12-19 overnight: **labClaudio v0.1.6 committed and pushed** (`0d3a449`, merge of worktree-labels-zero-margins with main's margins kept; worktree + branch removed). Includes 18b per-style check, items 19–23, F4 (/ping CORS), F5 (GUI installer venvs + repoint choice). pytest 199 passed / 1 skipped, node 14/14. Tracker for Marco: `TESTS-FOR-MARCO.md` (this folder). site/hub.html unchanged (no deploy needed).
