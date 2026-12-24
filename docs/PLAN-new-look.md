# The new look: three stages

Chosen by Marco on 2026-12-24 from ten prototypes (`docs/design/alternatives/`, open `index.html` there). Decisions and reasons: `DECISIONS.md`, last entry.

| Stage | What | State |
|---|---|---|
| 1. Tidy + cover wall (4A + covers of 4B) | one player that goes on across tabs, one search box, Covers / Flick / List, BPM ranges and ±8 % filters, What next?, start page | merged into main in both repos on this Mac on 2026-12-24; **not pushed, not deployed** |
| 1b. Look picker | Standard, White label, Booth; in Settings and on the start page | built and reviewed on branch `look-picker`, not merged |
| 2. One desk (1A) | Collection and Shelves become one page | not started |
| 3. Tempo map (5A) | the map as a page of its own, using the rules of What next? (`what-next.js`) | prototype only: curved lines, zoom on the BPM range |

## Where stage 1 lives
- `labClaudio/arrivals/ui/`: `player.js` (the bar), `search.js` (header search), `covers.js` (wall and flick), `records.js` (BPM ranges, 45 at 33), `what-next.js`.
- `labClaudio/arrivals/pairings.py`: good pairings, `pairings.json` in the data folder. Not on the public site.
- `viewer/page.py`: makes the public pages from the same files; `viewer/site/controls*.txt` are the lists of buttons it checks.

## Where the looks live
- `labClaudio/arrivals/ui/looks.css` (colours, letters, shapes per look) and `fonts/` (Archivo, Saira, Courier Prime, open licences beside them); the picker itself is in `shell.js`.
- A new page needs `<link rel="stylesheet" href="/ui/looks.css">` before `</head>`; a new look needs a block in `looks.css` and a line in `LOOKS`.

## To release stage 1, in this order (each needs Marco's yes)
1. Done on 2026-12-24: merged in both repos, app restarted. Use it for a day.
2. Push, run `viewer/news.py --apply` (Bandcamp cards get their player), build and deploy the public site.
3. A new app version for the testers.

## Checks
- `labClaudio/arrivals/tests/js/keys-browser.test.cjs` presses real keys in Chrome against a stub server: O orders only on the visible New releases page, once per press. Run it after any change to `player.js`, `shell.js`, `search.js` or `tracker.html`.
- One code review on 2026-12-24: 12 findings, all fixed. Not tried yet: Safari and the Mac app window.

## Known limits
- The first `viewer/news.py --apply` after the merge asks Bandcamp again for about 120 cards: roughly 15 minutes at the pace measured (8 cards in 68 seconds).
- Bandcamp, YouTube and SoundCloud players never say when they end, so "Autoplay next" stops on them, as before.
- A browser only starts sound after a click in the page, so after a reload the player is empty: it does not remember the last record.
