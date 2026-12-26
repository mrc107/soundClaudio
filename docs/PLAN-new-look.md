# The new look: three stages

Chosen by Marco on 2026-12-24 from ten prototypes (`docs/design/alternatives/`, open `index.html` there). Decisions and reasons: `DECISIONS.md`, last entry.

| Stage | What | State |
|---|---|---|
| 1. Tidy + cover wall (4A + covers of 4B) | one player that goes on across tabs, one search box, Covers / Flick / List, BPM ranges and ±8 % filters, What next?, start page | merged, pushed, and live on the public site since 2026-12-25 |
| 1b. Look picker | Standard, White label, Booth; in Settings and on the start page | merged, pushed, and live on the public site since 2026-12-25 |
| 2. One desk (1A) | a layout to choose; Collection and Shelves become one section | built 2026-12-26, live (see the handoff of that day) |
| 3. Tempo map (5A) | a view inside Collection in every layout, using the rules of What next? (`what-next.js`) | built 2026-12-26, live (see the handoff of that day) |

## Build plan (approved by Marco on 2026-12-25)
Decisions: `DECISIONS.md`, 2026-12-25. Built in `~/coding/soundClaudio-layouts` (branch `layouts-queue` in both repos), so the running app is not touched. **Not approved:** pushes, deploys, releases, and the merge into main's running app; each needs Marco's yes.

What it becomes: three layouts (Classic, Tidy, One desk; One desk falls back to Tidy on narrow windows), four views of Collection in every layout (List with Records / Tracks, Covers with Flick inside, Crates, Tempo map), YouTube first with a Bandcamp switch, and a queue.

| Stage | Tasks |
|---|---|
| 0. Test | 1. Does YouTube report "ended" (Chrome, Safari, Mac app, iPhone; with ads; with the visitor's own ad blocker)? Where it fails, Next is pressed by hand |
| 1. YouTube first | 2. Source rule and switch (`player.js`, BPM tapping in `app.html`, `tracker/previews.py`). 3. Public site |
| 2. Queue | 4. Rules (`ui/queue.js`). 5. Playing next and Next in the player. 6. Drag and drop: mouse, touch, keyboard. 7. Play next / Add to queue buttons. 8. Public site |
| 3. One Collection | 9. Complete data for every record, also without a shelf plan. 10. Merged list in `shelves.html`. 11. View switch, old links. 12. Public site |
| 4. Tempo map | 13. Bands from styles, not crate codes. 14. Map and record panel. 15. Public site |
| 5. Layouts | 16. `data-layout`, `layouts.css`. 17. One desk. 18. Classic. 19. Public site |

Rules for the build:
- The two pages stay two files: `app.html` keeps Covers, start page and Print; `shelves.html` gets List, Crates and map. One switch links them.
- The Bandcamp switch shows only when a record has both, is not remembered, and opens the album. Exact tracks would need a slow lookup of 739 albums: later.
- A queued release plays its matched tracks in order, each video once; with no match, all its videos. A queued track without a video waits on Bandcamp or is skipped with a note; it never plays another track silently.
- No key pressed in the queue may reach the page (O orders records on New releases). No ad blocking in the app or on the site.
- New releases gets no queue buttons for now. The queue is kept in `sessionStorage`.
- Each stage ends with the test suites once and one code review.

**Built on 2026-12-26.** Stage 0 found that YouTube reports "ended" on `http://127.0.0.1` and `localhost` in headless Chrome; Safari, the Mac app, iPhone, ads and ad blockers are still to be tried by hand. 20,000 made-up records: every view opens in under 0.5 s.

Found in the code on 2026-12-25:
- The prototype's map bands are tied to Marco's crate codes (`FAM` in `docs/design/alternatives/core.js`). For other users they must come from the styles.
- In One desk the right side is the record panel, where the app now has the print queue: the queue moves to Print, with its number in the side bar.
- `app.html` and `shelves.html` are two pages with their own styles and their own data; joining them is the largest step. `viewer/page.py` swaps exact pieces of their text, so it changes with them.
- Classic differs from Tidy in: list instead of covers, search inside the page, BPM as dots, players at the side (None / Single / Multiple; the new Classic keeps the single player).

## Where stage 1 lives
- `labClaudio/arrivals/ui/`: `player.js` (the bar), `search.js` (header search), `covers.js` (wall and flick), `records.js` (BPM ranges, 45 at 33), `what-next.js`.
- `labClaudio/arrivals/pairings.py`: good pairings, `pairings.json` in the data folder. Not on the public site.
- `viewer/page.py`: makes the public pages from the same files; `viewer/site/controls*.txt` are the lists of buttons it checks.

## Where the looks live
- `labClaudio/arrivals/ui/looks.css` (colours, letters, shapes per look) and `fonts/` (Archivo, Saira, Courier Prime, open licences beside them); the picker itself is in `shell.js`.
- A new page needs `<link rel="stylesheet" href="/ui/looks.css">` before `</head>`; a new look needs a block in `looks.css` and a line in `LOOKS`.

## To release stage 1, in this order (each needs Marco's yes)
1. Done on 2026-12-24: merged in both repos, app restarted.
2. Done on 2026-12-25: pushed, public site built and deployed. **Not done:** `viewer/news.py --apply` (Bandcamp cards get their player).
3. A new app version for the testers: check the state in the newest handoff.

## Checks
- `labClaudio/arrivals/tests/js/keys-browser.test.cjs` presses real keys in Chrome against a stub server: O orders only on the visible New releases page, once per press. Run it after any change to `player.js`, `shell.js`, `search.js` or `tracker.html`.
- One code review on 2026-12-24: 12 findings, all fixed. Not tried yet: Safari and the Mac app window.

## Known limits
- The first `viewer/news.py --apply` after the merge asks Bandcamp again for about 120 cards: roughly 15 minutes at the pace measured (8 cards in 68 seconds).
- Bandcamp, YouTube and SoundCloud players never say when they end, so "Autoplay next" stops on them, as before.
- A browser only starts sound after a click in the page, so after a reload the player is empty: it does not remember the last record.
