# How to run, test and publish each part

Look here before searching the repos. Commands start from the hub folder (`~/Documents/GitHub/soundClaudio`) unless a line says otherwise.
Add a missing command the moment you find it, after running it. Names of settings only, never their values. Run on 2026-12-24 unless marked.

## Tools
| What | Version / place |
|---|---|
| node | 26 (Homebrew); no `package.json`, no install step: tests use only node's own test runner |
| wrangler | 4, through `npx wrangler`; each site has its own config file, always name it with `-c` |
| labClaudio's Python | 3.12: `~/Library/"Application Support"/soundClaudio/labClaudio/venvs/arrivals/bin/python` (below: `$VP`) |
| Hub Python (`viewer/`) | plain `python3`, standard library only; `viewer/news.py` is the exception and needs `$VP` |

`VP=~/Library/"Application Support"/soundClaudio/labClaudio/venvs/arrivals/bin/python`, then call it as `"$VP"` (the path has a space).

## Tests
| Part | Command |
|---|---|
| Hub: site and workers | `node --test tests` |
| Hub: shared site builder | `python3 -m unittest discover -s viewer/tests` |
| Hub: the public page `/get` (part of the shared site, made from `README.md`) | `python3 -m unittest discover -s download/tests` |
| labClaudio, Python | `cd labClaudio && "$VP" -m pytest -q arrivals/tests tracker/tests macapp/tests` |
| labClaudio, page code | `cd labClaudio && node --test arrivals/tests/js macapp/tests/js` |
| Demo copy for a friend | `python3 -m unittest discover -s demo/tests` |
| trackClaudio | `cd trackClaudio && node --test tests` |

## The running app
- `http://127.0.0.1:8766`, serving straight from `labClaudio/`. HTML, CSS and JS changes show on reload; **Python changes need a restart** (ask Marco first).
- Port: `LABCLAUDIO_PORT` overrides the settings file. Tracker database: `LABCLAUDIO_TRACKER_DB` overrides the default place. For tests on real data use a copy of the database, never the original.

## A demo copy for a friend
- `/opt/homebrew/bin/python3 demo/build_demo.py` is a dry run: it makes the clean copy, checks it for private things and says what is in it. Add `--apply` to build both apps (about two minutes) into `~/Library/Caches/soundClaudio-build/demo/`.
- It reads the running app's records and database and changes nothing. Only committed program files go in: commit first.
- What is off and what works: the lists at the top of `labClaudio/demo.py`. What leaves the Mac: the lists at the top of `demo/build_demo.py`.

## Sites (every deploy needs Marco's yes)
| Site | Config | Deploy |
|---|---|---|
| Hub website, worker `djadmin` | `wrangler.jsonc` | `npx wrangler deploy` (not run in this check) |
| Shared read-only site, worker `soundclaudio-viewer` | `wrangler.viewer.jsonc` | build first, see `viewer/README.md`; then `npx wrangler deploy -c wrangler.viewer.jsonc` |
| QR scan pages, worker `djadmin-scan` | `wrangler.scan.jsonc` | not deployed yet |
| Old tracker (Apps Script) | in `trackClaudio/` | `deploy-tracker` (a function in `~/.zshrc`, asks before it pushes; not run in this check) |

- Secrets of the shared site: `TEAM_DOMAIN`, `POLICY_AUD`, `FRIENDS`. Set with `npx wrangler secret put <NAME> -c wrangler.viewer.jsonc`.
- A changed secret takes up to a minute to reach every server: until then some files of a page may still be refused. Reload.
- After a wanted change in one of the app's shared pages: `python3 viewer/page.py --save-controls`, otherwise the export stops.
- Check the shared site locally: `python3 viewer/preview.py`, port 8790. It has no login and no security headers.

## Gotchas
- Build the Mac app outside `~/Documents`: iCloud breaks code signing. Release steps: `labClaudio/installer/make_release.py` (not run in this check).
- Never run `git submodule update` or `git submodule absorbgitdirs` on labClaudio.
- zsh does not split unquoted variables, and unquoted `--include=*.py` fails: quote it.
