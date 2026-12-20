# Tests and checks left for Marco

Living list. Each line: what, why only you can do it, and status. The overnight workflow (2026-12-19) updates it.
Revert point for everything done that night: `~/Backups/soundClaudio_20261219_preworkflow/` (git bundles of all 4 repos + HEADs,
uncommitted labClaudio work, data files, service plist, shell history backup). See "How to revert" at the bottom.

## Only you can do these
- [ ] **Tester retry (20 Dec):** ask the tester to start again from the PUBLIC page https://github.com/mrc107/labclaudio (README there; download `Install-labClaudio-0.1.7.zip` from Releases, not the green Code button). Note where they get stuck.
- [ ] **Tracker website still talks to the service:** open the hub page / Arrivals on the live site and check it shows "Running: labClaudio 0.1.7" and the Labels button works (service renamed to `local.soundclaudio.labclaudio`; `/ping` keeps api 1 and the alias "djadmin-labels").
- [ ] **Licence:** `labClaudio/LICENSE` is a placeholder (personal use, non-commercial) and is now PUBLIC on mrc107/labclaudio. Choose the real licence.
- [ ] **Apps Script origins:** your `labclaudio.toml` has `script_hosts = ["*"]` so the tracker keeps working; pin the real sandbox host later.
- [ ] **Print-preset work:** your uncommitted printpage.py / make_labels_info89.py / test_print_presets.py changes went back to the committed version around 02:04 on 20 Dec (cause unknown). Copies: `~/Backups/soundClaudio_integrate_20261220_015840/uncommitted_print_work/`. Restore if you still want them.
- [ ] Small: the site's Settings/Arrivals texts still say "djadmin-labels" (not deployed); doctor.py lists records_v9 as newest (text sort; the app itself uses v11).
- [ ] **Print button test (20 Dec, after it is built):** Acrobat Reader proved unreliable (cropped picture, one blank label). Planned: a Print button on the app's Done page that sends the PDF with `lp` at the exact label size. Test one label once it exists. Backups/draft: `~/Backups/soundClaudio_20261220_acrobat/`.
- [ ] Tap accuracy: tap 5 records Rekordbox already knows, compare (needs ears + a turntable).
- [ ] Access login check of `/` and `/hub.html` on the live site (needs your Cloudflare Access login).
- [ ] One real print on the DYMO (needs paper loaded) — reprint 38888133 too (its stored label still shows C1 60.1).
  - Update 2026-12-19 overnight: the 38888133 labels were re-made (not printed): `labClaudio/arrivals/batches/2026-12-19/labels_89x36.pdf` and `.../selection/labels_89x36_bpm.pdf` show C1 at 120. Take one look at page 3 of the BPM PDF before printing.
- [ ] Try the tap page on 3–4 releases with players: does the player title match the tracklist? Is the space-bar bar comfortable?
- [ ] Close and reopen every Terminal window once (open shells still hold the old Discogs token in memory and could write it back to `~/.zsh_history`).
- [ ] **Pin the tracker's sandbox host**: open the Apps Script tracker page, read its origin in the browser console, put it in `labClaudio/djadmin.toml` under `[integration] script_hosts`. Until then "Add to Discogs" from the tracker page gets a 403 (the app on 127.0.0.1:8766 works). Then confirm the tracker page still talks to the labels service.
- [ ] **Keep or remove the Discogs copy of 38888133** made by the real test (instance 2216862672, BPM field filled). To remove it: see "Real Discogs test" below.
- [ ] Open `hub.html` on the live site and check it shows the labels app version (the service now allows it; hub.html itself did not change, so no deploy is needed).
- [ ] Run one real "Add to Discogs" with 2+ releases and watch the "n of N done" count.
- [ ] Decide: should the tap-page hint show more than 3 styles (now "Deep House ~124.4 · Drum n Bass ~85 · Bass Music ~69.6 or ~123.6", Dubstep left out)?
- [ ] GUI installer: click through "Keep the current install / Switch to this folder" once in the real app (only API tests so far). The refusal text still says "run again with --repoint" (slightly off for the GUI).
- [ ] Disk clean-up by hand when convenient: an old `arrivals/.venv` from earlier installs, and an `arrivals.bak_<time>` folder the installer leaves after each runtime upgrade (large).
- [ ] Known small bug, not fixed: `arrivals.py collect --dry-run` always says "would add", even when the release is already in the collection (it does not ask Discogs).
- [ ] Low: the djAdmin site address (workers.dev) is written into the code and ships in the release zips. Fine for you; change before sharing the app.

## Done for you overnight (check the result)
(filled in by the workflow)

### 2026-12-19 (night) — labClaudio v0.1.6 shipped
- **Decisions applied:** D1 token removed from shell history (one app copy kept), D2 not rotated, D3 zero-margins branch merged (main's measured margins kept), 18a Dubstep ~121 left as learned, 18b per-style check for mixed records, 19–23 + F4 + F5 done. Details: `DECISIONS.md` (2026-12-19 entries).
- **Code:** labClaudio commit `0d3a449` (merge commit; branch `worktree-labels-zero-margins` and its worktree removed with `-d`, it was fully merged), pushed to main. Hub commit `290aa03` "bump labClaudio v0.1.6 + docs", pushed.
- **Tests (final run before commit):** pytest 199 passed / 1 skipped; node --test 14/14; app.html inline-script syntax check OK. New guard test: every module a packaged file imports from its own folder is in the package.
- **Release:** https://github.com/mrc107/labClaudio/releases/tag/v0.1.6 (tag at `0d3a449d8a9c63e70ea46aef5e54899fbbd5f478`): `djadmin-labels-0.1.6.zip`, `djadmin-labels-legacy-0.1.6.zip`, `Install-djadmin-labels-0.1.6.zip`, each with `.sha256` (all three checksums re-checked). Leak scan of all three (incl. the app's payload): 0 hits. The zips contain `arrivals/tempo_profile.py` and the new `app.html` (byte-identical).
- **Service:** restarted; `http://127.0.0.1:8766/ping` reports **0.1.6**.
- **Browser checks (a–g), all passed:** Make 38888133 to Done with the add blocked (Try again / Not now worked); "Make labels for this release"; ½ saved 62.4 then restored to 124.7 checked; Re-scan + Skip saves nothing; warning "300 is unusual for Deep House"; hint + space-bar bar overlay with no layout shift, tracklist highlight; Edit keeps the Collection ticks. 3 small bugs found and fixed (Back targets, add-box name).
- **Real Discogs test:** passed. 38888133 added once (instance 2216862672, folder 1); all 13 BPM lines in its Discogs field match the Mac. A second `add` reports "already in the collection (1x)". Before/after: `~/Backups/soundClaudio_20261219_preworkflow/real-test-before.json` / `real-test-after.json`. This also answered the open question "does Discogs return an empty list for a release you do not own": yes, empty list (not 404).
  - Revert (removes that copy; NOT run):
    `cd ~/Documents/GitHub/soundClaudio/labClaudio/arrivals && "$HOME/Library/Application Support/labClaudio/venvs/arrivals/bin/python" -c "import arrivals as A; A.discogs(f'/users/{A.USER}/collection/folders/1/releases/38888133/instances/2216862672', method='DELETE')"`
- **Docs:** user sections in `labClaudio/README.md` and `labClaudio/arrivals/README.md` (Edit BPMs, Add to Discogs, tempo warning/guide, tap player); new routes + `tempo_profile.py` in `labClaudio/CLAUDE.md`.
- **Housekeeping:** 115 `*.bak_*` files from the soundClaudio folders moved (not deleted) to `~/Backups/soundClaudio_20261219_preworkflow/bak-files/` with their folder paths.
- **Not deployed:** site/hub.html had no change, so no wrangler deploy is needed.
- **Build note:** `installer/build_app.py` needs a Python with pip; the service venv has none, so the app was built with `/opt/homebrew/bin/python3` (pip only downloads wheels into the build cache, nothing is installed).

## How to revert
- Code: `git -C <repo> reset --hard $(cat ~/Backups/soundClaudio_20261219_preworkflow/<repo>.HEAD)` (only after pushing a revert or if not pushed), or restore from the `.bundle`.
- Data: `tar xzf ~/Backups/soundClaudio_20261219_preworkflow/labClaudio-data.tgz` (paths inside the archive).
- Shell history: `cp ~/Backups/soundClaudio_20261219_preworkflow/zsh_history.bak_* ~/.zsh_history` (contains the token: delete that backup once you are happy).
