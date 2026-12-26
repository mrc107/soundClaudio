# Unattended work, 2026-12-26 (layouts-queue)

Read this first after any pause, limit reset or summary. Tick a line when it is done, add what was found, commit.

## Rules
- Work only in `~/coding/soundClaudio-layouts` (both repos, branch `layouts-queue`). Never edit or check out the live app folder. No `git submodule update` / `absorbgitdirs` on labClaudio.
- **Allowed since the owner's message before sleeping** ("push and commit and deploy as you will review anyway, i will test afterwards"): after task 6, with review findings fixed and all suites passing: merge `layouts-queue` into main in both repos, push both, deploy the public site, restart the app on this Mac.
- **Still not allowed:** an app release, anything on Discogs, Gmail or the real Sheet, Cloudflare settings or Access rules, writing real data, installing system software.
- No questions while the owner sleeps: take the careful default and write it here.
- One Opus code review for stage 5, no other reviewers. Tests once per group of changes.

## Tasks, in order
- [x] 1. Make the two new layout tests pass; restore any debug lines; commit both repos.
- [x] 1b. Order subject + expected date: built, reviewed, fixed (trackClaudio branch `order-subject`). Goes live in 6b: merge to master, push, `deploy-tracker`.
- [x] 2. Review of the layouts: 5 findings, all fixed with tests.
- [x] 3. Matrix of layouts, views, widths: no overflow or errors; fixed the Classic corner (closed drawer showing). Seen, not changed: the covers chip "BPM missing" counts records with no BPM too, the list chip does not (older than this work).
- [ ] 4. Same for the shared site built from the worktree (no edit controls, no private data).
- [x] 5. Keyboard: queue reorders with arrows, Home, End on the grip; record column keys do not reach the page; list keeps focus on refresh (tested).
- [x] 6. 20,000 made-up records: every view opens in under 0.5 s in Tidy and One desk (List 0.34, Tracks 0.31, map 0.25, Covers 0.47). Nothing to change.
- [ ] 6b. Publish (DONE: tags, merge, suites, push, Apps Script @21, website, app restart. LEFT: public site, after task 4). Before: check the live folder is clean and nobody else is working in it; tag both mains `before-layouts`; note the current worker version ids; check new hub commits for names, emails, tokens. Then merge, run the suites on main, push, deploy (`docs/RUN.md`), restart the app, check the pages answer. If a check fails, stop and write it here.
- [x] 7. Docs: PLAN-new-look results, app "what is new" text (no version bump), CLAUDE.md state, one handoff note, START-HERE row, DECISIONS entries.
- [x] 8. Morning checklist in the handoff: Safari, Mac app window, iPhone, ad blocker, what was published, and how to go back.
- [ ] 9. When all is ticked: delete the cron job, stop the caffeinate process, write the final report.

## Notes
