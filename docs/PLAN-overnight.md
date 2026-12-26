# Unattended work, 2026-12-26 (layouts-queue)

Read this first after any pause, limit reset or summary. Tick a line when it is done, add what was found, commit.

## Rules
- Work only in `~/coding/soundClaudio-layouts` (both repos, branch `layouts-queue`). Never edit or check out the live app folder. No `git submodule update` / `absorbgitdirs` on labClaudio.
- **Not allowed:** push, deploy, release, merge into main, anything on Discogs, Cloudflare, Gmail or the real Sheet, writing real data, installing system software. Leave such things as a question for the morning.
- No questions while the owner sleeps: take the careful default and write it here.
- One Opus code review for stage 5, no other reviewers. Tests once per group of changes.

## Tasks, in order
- [ ] 1. Make the two new layout tests pass; restore any debug lines; commit both repos.
- [ ] 2. One review of everything since `557bb13` (labClaudio) / `4605982` (hub): review fixes, layouts, picker. Fix the findings, with tests.
- [ ] 3. Look at every layout x view at 390, 900, 1120, 1300, 1500 px and in the three looks (headless Chrome). Fix what is broken.
- [ ] 4. Same for the shared site built from the worktree (no edit controls, no private data).
- [ ] 5. Keyboard and focus pass through queue, map and record panel.
- [ ] 6. Scale check with 20,000 made-up records: time List, Covers, map; fix only what is clearly slow.
- [ ] 7. Docs: PLAN-new-look results, app "what is new" text (no version bump), CLAUDE.md state, one handoff note, START-HERE row, DECISIONS entries.
- [ ] 8. Morning checklist in the handoff: Safari, Mac app window, iPhone, ad blocker, then the merge / push / deploy steps (not run), with a way back.
- [ ] 9. When all is ticked: delete the cron job, stop the caffeinate process, write the final report.

## Notes
