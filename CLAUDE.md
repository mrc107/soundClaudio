# soundClaudio — living CLAUDE.md

Parent of three products, plus (planned) the hub website:
- **labClaudio**: labels app. Today at `~/Documents/labels` (repo mrc107/djadmin-labels, LaunchAgent `local.djadmin.labels`, port 8766).
- **trackClaudio**: djAdmin / Ultrasuoni tracker. Today at `~/coding/ultrasuoni-tracker` (repo mrc107/djAdmin, Worker `djadmin`, Apps Script).
- **crateClaudio**: shelving. Planned as a web page on the hub. Today it is the Shelves page inside labels.
- **soundClaudio** (this folder): planned to become the hub website repo, with the three as git submodules.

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
- **Cloudflare:** use wrangler for the `djadmin` worker (it has `wrangler.jsonc`); `cf` only for build settings.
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
