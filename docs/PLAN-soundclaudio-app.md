# Plan v2: soundClaudio Mac app — tracker off Google + claudiOrg shelving for any user

## Decisions (yours)
- The shelving section is now called **claudiOrg** (it replaces crateClaudio / "shelveClaudio").
- The tracker section is called **traClaudio** (2026-12-21; the repo is still mrc107/trackClaudio, rename later only with a yes).
- **soundClaudio.app** is the one app. It contains labClaudio (Labels), traClaudio (Tracker) and claudiOrg (Shelving), and grows out of the labClaudio.app we just built.
- Design: all sections share labClaudio's current style, extracted into DESIGN.md + sound.css, with restrained vinyl/music motifs (2026-12-21).
- Tracker: the new app becomes the main one. The Google Apps Script stays installed as a safety copy (no 2–3 week trial); its 30-min trigger can be switched off later with your yes.
- Gmail over IMAP with an app password in the Keychain: approved.

## What I found (confirmed)
- The shelf layout is hard-coded (`shelf/build.py` LAYOUT A 5×2, B 4×4, C 1×4; MULTI in `shelf/plan.py`). A new user has no shelf_plan.csv, so the page is empty and can't be set up.
- The tracker's rules are already portable (backfill.js, orders.js, Parse.js, schema.js, JSON fixtures).

## Model plan to stay within the token limit
- Default model for builders: **Sonnet**, given precise specs that I write first. Sonnet costs much less than Opus per token.
- **Opus only where mistakes are expensive:** the generic shelf planner (it must reproduce your plan exactly) and the final review.
- **Haiku** for mechanical work: docs, the checklist, renaming strings and paths.
- Effort: high only for the planner, IMAP and review; medium for UI; low for docs.
- Run it as **two separate workflows**, so one hitting the limit doesn't lose the other: W1 claudiOrg, then W2 Tracker. Each one resumes from its last finished agent if the limit stops it.
- Estimated total: about 0.9–1.3M tokens (down from 1.5–2.5M on all-Opus); inferred, not measured.

## W1 — claudiOrg shelving (first)
- A. Setup wizard (Sonnet, medium): number of units, each unit's shape a×b, crate capacity → `shelf_layout.json`. Your current layout is saved as your file, so nothing changes for you.
- B. Generic planner (Opus, high): same algorithm; cubes given to sections by size, filled in reading order. Atomic write + backup. Test: your collection + your layout = today's plan, exactly.
- C. Move releases (Sonnet, high): pick by search or filters (year, country, genre, style, artist, label, tag) → move to a cube or section. Moves are saved as pins that survive a re-plan; undo the last move.
- D. Track filter (Sonnet, medium): filter tracks by BPM range or another track field → select tracks or the whole releases containing them → send them to the mover (e.g. all releases with a 90 BPM techno track → B2.3).
- Review (Opus, medium) + docs (Haiku, low).

## W2 — Tracker in the app (second)
- E. Python tracker core + SQLite from schema.js; must pass the same JSON fixtures as the JS code (Sonnet, high).
- F. IMAP layer: X-GM-RAW search, X-GM-LABELS, drafts; app password in the Keychain; tested against a fake IMAP server, never your mailbox (Sonnet, high).
- G. Integrate (Opus, high): Tracker pages served by the local server under the same API names; the app's own 30-min job; one-time read-only import of the Sheet into SQLite with a dry-run report; rename to soundClaudio.app with three sections.
- Review (Opus, high) + docs (Haiku, low).

## Guardrails
- No push, deploy or release without your yes. Your live service, Sheet and Gmail are untouched; tests use a fake HOME and fake IMAP.
- Risks: matching your current plan exactly with the generic planner; Gmail IMAP quirks with labels and drafts.
