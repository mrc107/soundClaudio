# viewer: the read-only collection site

A copy of Marco's collection and shelves that chosen friends can browse and play. Plan: `docs/PLAN-sharing.md`, Stage A.
**Live since 2026-12-24** at `soundclaudio.uovo.cc`. Addresses: `/` (start page), `/collection`, `/shelves`, `/news` (the app's Shops > New releases; the old `/tracker` forwards), and `/get`: the README and the
installers, made by `download/getpage.py`. `/get` is the only path the worker serves without a login. After a README change: export and deploy again.

## Publish
1. `~/Library/"Application Support"/soundClaudio/labClaudio/venvs/arrivals/bin/python viewer/news.py --apply` (news and previews, from a copy of the tracker's database; only new cards are looked up).
2. `python3 viewer/export.py` (dry run), then `--write`. Check it with `python3 viewer/preview.py`.
3. `npx wrangler deploy -c wrangler.viewer.jsonc`, then in a private window `/`, `/news`, `/data/collection.json`, `/data/news.json` and one cover must ask for a login.

## How it fits together
    labClaudio on the Mac (127.0.0.1:8766, only read) -> export.py -> viewer/dist/ -> (later) wrangler deploy -> worker + login

- The site is **static files plus one small worker**. There is no write endpoint and no publish key: a new copy goes online only with a deploy.
- Every request (pages, data, covers) passes through the worker, which checks the Cloudflare Access login and the friend's switches.
- Rollback is `npx wrangler rollback -c wrangler.viewer.jsonc`.
- `viewer/dist/` is generated and git-ignored: it holds the real collection.

## The pages are the app's own pages
`viewer/page.py` takes `shelves.html`, `app.html` (Collection) and `tracker/tracker.html` (New releases) from `labClaudio/arrivals/ui/` at every
export and changes a few exact strings. `readonly.js` answers the pages' requests from the published files and refuses everything else;
`readonly.css` hides the controls that edit, print, buy or select. A change in the app that no longer fits stops the export with a message.
(Decided by Marco 2026-12-24: reuse the pages, no second design; mirror the app without the editable parts.)

Not mirrored, because they only edit or are private: Print, Settings, Orders, Deliveries, Shop bills, Shop settings, "Check for new mail".

After a wanted change in the app's page, check that no new control edits data, then save the list of controls: `python3 viewer/page.py --save-controls`.

The music goes on when a visitor changes page: the page that started it stays, and the next pages open in a frame inside it (`player.js`). So every page has
the same security rules (`worker/viewer.mjs`): pictures and sound from any https address, players only from Bandcamp, YouTube and SoundCloud, frames only by the site itself.
Because of that, the start page and Collection may also load cover pictures from the shops (Marco, 2026-12-24).

## Files
| Path | What |
|---|---|
| `viewer/export.py` | builds `dist/`; dry run by default, `--write` to build |
| `viewer/news.py` | collects the news cards and their players into `dist-news.json` (git-ignored) |
| `viewer/page.py` | makes the shared pages from the app's pages |
| `viewer/site/` | `readonly.js` and `readonly.css`: the only page files of our own; `controls*.txt`: the lists of buttons |
| `download/` | the page `/get`: `page.html`, its look and script, and `getpage.py`, which turns the README into it |
| `viewer/fetch_links.py` | fills missing player links and covers through labClaudio; dry run by default, `--apply --limit N` |
| `viewer/preview.py` | shows `dist/` on 127.0.0.1 only, no login, never deployed |
| `worker/viewer.mjs`, `wrangler.viewer.jsonc` | login check, switches, security headers; deploy config |
| `viewer/tests/`, `tests/viewer.test.js` | `python3 -m unittest discover -s viewer/tests`, `node --test tests` |

## Contract: `dist/data/collection.json`

    {"version": 1, "generated": "2026-12-24",
     "cubes":   [{"code": "A1.1", "unit": "A", "col": 1, "row": 1, "sections": ["Dub techno 1/2"]}],
     "records": [{"id": "34216906", "artist": "", "title": "", "label": "", "catno": "", "year": "2023", "country": "DK",
                  "styles": ["Deep House"], "genres": ["Electronic"], "cube": "A1.1", "section": "Dub techno 1/2", "added": "2025-06-08", "place": 1, "cover": true,
                  "rpm": "45", "bandcamp": "1234567890", "videos": [{"id": "dQw4w9WgXcQ", "title": ""}],
                  "tracks": [{"pos": "A1", "title": "", "artist": "", "bpm": 128}]}]}

- `id` is the public Discogs release number. `place` is the position in the crate, from 1. Records without a crate have cube "" and place 0: they show only on the Collection page.
- These are the ONLY keys; any other key stops the export.
- `added` is the date the record was added (Marco, 2026-12-24: friends may see it), or empty.
- `rpm` is the speed printed on the record: "33", "45", "33/45" or empty. The filter "45s at 33" needs it.
- Never exported: good pairings (What next? works without them here), label-PDF state, BPM source, the Rekordbox column, file paths, orders, prices, tokens.

## Contract: `dist/data/news.json`
Cards that are open or on the wishlist, with only the keys in `news.py` `CARD_KEYS`. Never: mail text, subject, link to the mail, notes, choices
(ordered, skipped, wishlist: an open and a wishlist card look the same), shop account, bills. Links lose their tracking and tokens; private share links
(SoundCloud `/s-…`, Samply, Dropbox) are left out; a price only when it came from the shop's public page. A few titles are still the words of the link in the mail.

## Contract: worker
- **`OPEN` = "yes"** in `wrangler.viewer.jsonc`: every page is public, still read-only, and the three settings below are not used (Marco, 2026-12-24).
  Cloudflare Access must let everyone through too: a rule with action Bypass, include Everyone, on every Access application of the site.
  To close the site again: change that rule back to Allow for chosen addresses, remove `OPEN`, and deploy.
- Env: `TEAM_DOMAIN`, `POLICY_AUD` (Access), `FRIENDS` (a secret, because it holds email addresses):
  `{"friend@example.com": ["collection"], "other@example.com": ["collection", "space", "news"]}`.
- `collection` opens Collection and Shelves, `news` opens New releases (page, script and data). Unknown address, missing switch, missing or broken settings: refused.
- Only GET and HEAD. Everything else is 405.
