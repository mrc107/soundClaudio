# viewer: the read-only collection site

A copy of Marco's collection and shelves that chosen friends can browse and play. Plan: `docs/PLAN-sharing.md`, Stage A.
**Status 2026-12-24: built and reviewed on the Mac; nothing is committed or online.** The link and cover fetch is still running
(`fetch_links.py --apply --limit 2000 --pause 1.5`, safe to stop and run again). When it ends: `export.py --write`, then Marco checks the preview.

After the first deploy, check in a private window that `/`, `/data/collection.json` and one cover all ask for a login, and that the workers.dev address is dead.

## How it fits together
    labClaudio on the Mac (127.0.0.1:8766, only read) -> export.py -> viewer/dist/ -> (later) wrangler deploy -> worker + login

- The site is **static files plus one small worker**. There is no write endpoint and no publish key: a new copy goes online only with a deploy.
- Every request (pages, data, covers) passes through the worker, which checks the Cloudflare Access login and the friend's switches.
- Rollback is `npx wrangler rollback -c wrangler.viewer.jsonc`.
- `viewer/dist/` is generated and git-ignored: it holds the real collection.

## The page is the app's own Shelves page
`viewer/page.py` takes `labClaudio/arrivals/ui/shelves.html` at every export, removes the cart and Rekordbox scripts, and changes a few
exact strings. `readonly.js` answers the page's requests from the published file and refuses everything else; `readonly.css` hides the
controls that edit, print, buy or select. A change in the app that no longer fits stops the export with a message, so check it after changing
the Shelves page. (Decided by Marco 2026-12-24: reuse the page, no second design.)

After a wanted change in the app's page, check that no new control edits data, then save the list of controls: `python3 viewer/page.py --save-controls`.

## Files
| Path | What |
|---|---|
| `viewer/export.py` | builds `dist/`; dry run by default, `--write` to build |
| `viewer/page.py` | makes the shared page from the app's page |
| `viewer/site/` | `readonly.js`, `readonly.css`: the only page files of our own |
| `viewer/fetch_links.py` | fills missing player links and covers through labClaudio; dry run by default, `--apply --limit N` |
| `viewer/preview.py` | shows `dist/` on 127.0.0.1 only, no login, never deployed |
| `worker/viewer.mjs`, `wrangler.viewer.jsonc` | login check, switches, security headers; deploy config |
| `viewer/tests/`, `tests/viewer.test.js` | `python3 -m unittest discover -s viewer/tests`, `node --test tests` |

## Contract: `dist/data/collection.json`

    {"version": 1, "generated": "2026-12-24",
     "cubes":   [{"code": "A1.1", "unit": "A", "col": 1, "row": 1, "sections": ["Dub techno 1/2"]}],
     "records": [{"id": "34216906", "artist": "", "title": "", "label": "", "catno": "", "year": "2023", "country": "DK",
                  "styles": ["Deep House"], "genres": ["Electronic"], "cube": "A1.1", "section": "Dub techno 1/2", "added": "2025-06-08", "place": 1, "cover": true,
                  "bandcamp": "1234567890", "videos": [{"id": "dQw4w9WgXcQ", "title": ""}],
                  "tracks": [{"pos": "A1", "title": "", "artist": "", "bpm": 128}]}]}

- `id` is the public Discogs release number. `place` is the position in the crate, from 1. Only records on a shelf are exported.
- These are the ONLY keys; any other key stops the export.
- `added` is the date the record was added (Marco, 2026-12-24: friends may see it), or empty.
- Never exported: label-PDF state, BPM source, the Rekordbox column, file paths, orders, prices, tokens.

## Contract: worker
- Env: `TEAM_DOMAIN`, `POLICY_AUD` (Access), `FRIENDS` (a secret, because it holds email addresses):
  `{"friend@example.com": ["collection"], "other@example.com": ["collection", "space", "news"]}`.
- Only `collection` opens this site. Unknown address, missing switch, missing or broken settings: refused.
- Only GET and HEAD. Everything else is 405.
