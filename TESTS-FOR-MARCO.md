# Tests and checks left for Marco

Living list. Each line: what, why only you can do it, and status. The overnight workflow (2026-12-19) updates it.
Revert point for everything done that night: `~/Backups/soundClaudio_20261219_preworkflow/` (git bundles of all 4 repos + HEADs,
uncommitted labClaudio work, data files, service plist, shell history backup). See "How to revert" at the bottom.

## Only you can do these
- [ ] Tap accuracy: tap 5 records Rekordbox already knows, compare (needs ears + a turntable).
- [ ] Access login check of `/` and `/hub.html` on the live site (needs your Cloudflare Access login).
- [ ] One real print on the DYMO (needs paper loaded) — reprint 38888133 too (its stored label still shows C1 60.1).
- [ ] Try the tap page on 3–4 releases with players: does the player title match the tracklist? Is the space-bar bar comfortable?
- [ ] Close and reopen every Terminal window once (open shells still hold the old Discogs token in memory and could write it back to `~/.zsh_history`).

## Done for you overnight (check the result)
(filled in by the workflow)

## How to revert
- Code: `git -C <repo> reset --hard $(cat ~/Backups/soundClaudio_20261219_preworkflow/<repo>.HEAD)` (only after pushing a revert or if not pushed), or restore from the `.bundle`.
- Data: `tar xzf ~/Backups/soundClaudio_20261219_preworkflow/labClaudio-data.tgz` (paths inside the archive).
- Shell history: `cp ~/Backups/soundClaudio_20261219_preworkflow/zsh_history.bak_* ~/.zsh_history` (contains the token: delete that backup once you are happy).
