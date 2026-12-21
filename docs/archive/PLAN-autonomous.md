> **Archived 2026-12-21.** This plan was carried out: waves 1 to 3 and the deploy switch are logged in `CLAUDE.md` ("Current state", 2026-12-18 19:40). Kept for history; `CLAUDE.md` and `DECISIONS.md` win over it. Moved from the repo root.

# Plan: finish the soundClaudio reorganisation with parallel subagents (draft, 2026-12-18)

Status: **proposal, nothing run.** Written by the main session (`7fe50701`, "soundClaudio main").

## 1. Scope: what "the reorganisation" still needs
Feature work (tasks 3, 4, 6: labels without a collection copy, collection search, tap tempo) is **out of scope**: it stays interactive.

| ID | Work package | Touches | Depends on |
|---|---|---|---|
| R1 | **Installer fixes:** `setup_wizard.py:205` and `INSTALL-APP.md:19` default no longer `~/djadmin-labels`; a guard against overwriting a plist that points at another install; GUI `installer/gui/engine.py` uses `venvs.py` | labClaudio only | none |
| R2 | **labClaudio cleanup:** prune or merge the 6 worktrees (`git worktree remove` without `--force`); compare `~/djadmin-labels` with the real copy, then archive it | labClaudio, `~` | none |
| R3 | **GitHub:** `gh repo rename` djAdmin→trackClaudio and djadmin-labels→labClaudio; `gh repo create` private soundClaudio and crateClaudio; update remotes; rename the old clone `~/Documents/GitHub/djAdmin` to `.archived-20261218` | GitHub, remotes | none |
| R4 | **Hub repo:** `git init` soundClaudio; move `site/`, `worker/`, `wrangler.jsonc` out of trackClaudio **with history** (`git subtree split`); hub page with a `/ping` check per app; submodules for lab/track/crate | soundClaudio, trackClaudio | R3 |
| R5 | **Deploy switch:** `wrangler deploy` of the hub from the Mac (worker name stays `djadmin`); smoke test; **then** turn off auto-build on the old build; **only then** remove `site/` from trackClaudio | Cloudflare, trackClaudio | R4 |
| R6 | **Security:** `DISCOGS_PERSONAL_ACCESS_TOKEN` from `~/.zshrc:236` into the macOS Keychain; replace the backup copy `zshrc.copy` with a redacted one | `~/.zshrc`, backups | none |
| R7 | **Docs and memory:** per-repo CLAUDE.md, HANDOFF and DECISIONS; parent README with "how to bump a submodule"; `cs` project list (`~/.zshrc`); memory paths | docs, `~/.zshrc` | everything else |

**Ordering trap (found while planning):** the old Cloudflare build still deploys `djadmin` from trackClaudio `master` on every push.
If R4 removes `site/` from trackClaudio before R5 turns that build off, the next push deploys a broken site.
So "remove `site/` from trackClaudio" lives in R5, after the build is off.

## 2. Lanes (what can run in parallel)
Parallel only where agents never touch the same files, the same service or the same git repo:

```
Wave 1 (parallel):  Lane A = R1 → R2  (labClaudio)   Lane B = R3 (GitHub)   Lane C = R6 (~/.zshrc)
Wave 2:             Lane B continues = R4 (soundClaudio + trackClaudio)
Wave 3:             R5 (Cloudflare), alone
Wave 4:             R7 (docs + ~/.zshrc cs list), alone, after Lane C has released ~/.zshrc
```
Shared resources are serialised by the coordinator:
- port 8766 / the LaunchAgent (only Lane A may restart it);
- `~/.zshrc` (C, then R7);
- GitHub remotes (only Lane B).

At most 4 agents run at once.

## 3. Who does what
| Role | Agent | Why |
|---|---|---|
| Coordinator | this main session, or a `Workflow` script (deterministic: phases, retries, structured results) | Owns the task board and the approvals; the only one allowed to change shared resources |
| Lane A | `coder` (+ tdd-skill) for R1, `system-automator` for R2 | Code change with tests; filesystem and launchd |
| Lane B | `system-automator` with `gh`, then `coder` for the hub page | GitHub and git surgery |
| Lane C | `system-automator` | Keychain, shell rc |
| Gate after each lane | `code-reviewer` (read-only) | Your rule: review before every commit |
| R5 | `system-automator` + Cloudflare `wrangler` skill | Deploys |

## 4. How they communicate
**Hub-and-spoke, not a chat between agents.** Peer messages between agents are fragile and hard to audit.
- **Task board:** `soundClaudio/BOARD.md`, owned by the coordinator. One row per package: status, owner, agent, result, commit.
- **Agent → coordinator:** each agent returns a fixed JSON result: `{id, status: done|blocked|failed, commits, files_changed, checks_run, evidence, needs_approval}`. The coordinator updates BOARD.md.
- **Agent → agent:** only through the coordinator, which passes facts on. Example: Lane B's new repo URLs go into the R4 prompt.
- **Lock file:** `soundClaudio/.locks/<resource>` (service, zshrc, remotes). An agent takes the lock before touching a shared resource; the coordinator refuses overlaps.
- **Live progress:** the Workflow UI (`/workflows`) or BOARD.md. Background agents can also be asked for status through SendMessage.

## 5. "Without my input": what is honestly possible
Your own rules require an explicit yes for each outward-facing action. So autonomy needs **one approval up front, covering a fixed list**:
1. `gh repo rename` ×2 and `gh repo create` ×2 (private).
2. Push to `main`/`master` of the 4 repos, only after code-reviewer passes and the tests are green.
3. `wrangler deploy` of the hub as worker `djadmin` (same name, URL and Access login).
4. Turning off auto-build on the old Cloudflare build, **only if** the automatic smoke test passes.

Everything else needs no approval: local changes, with backups and dry runs first.

**What still needs you (cannot be automated honestly):**
- **Logging in to the live site through Cloudflare Access.** An agent can only check that the site redirects to the Access login (HTTP 302); it cannot log in as you.
- **A real label print.**
- **Approving permission prompts**, unless the commands are pre-allowed in settings.

## 6. Stop rules (safety)
- **Stop a lane** when a test fails after 2 fix attempts, a dry run shows something unexpected, a data file (`records_*.csv`, `*.db`, `bpm_overrides.csv`, `shelf_plan.csv`) would change, or the service stops answering `/ping` for more than 2 minutes.
- **Stop everything** when any backup check fails or when R5's smoke test fails. On a failed smoke test, roll back with `wrangler rollback` to the previous version.
- **Before wave 1:** a fresh backup (phase-0 style), and every step's rollback written on BOARD.md before it runs.

## 7. Cost and time (estimate, inferred)
- About 8 to 10 agent runs in total, at most 4 at once. This is within the "small workflow" guideline per wave.
- About 1 to 2 hours of wall time.
- Your time: one approval up front, then about 10 minutes at the end (Access login check, one print).

## 8. What breaks first at 100x
1. **The coordinator's task board as the single source of truth.** It needs to become a real tracker (the `project-manager` skill, or GitHub Issues) once more than one person works on this.
2. **Locks are plain files:** fine for one machine, not for several.

## 9. People to ask
Someone who has moved a Cloudflare Workers project between repos with Workers Builds, and someone who runs agent pipelines with approval gates (Claude Code Workflows, or GitHub Actions with environments).
