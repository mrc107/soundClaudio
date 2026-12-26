# DECISIONS — soundClaudio

## 2026-12-18 — Parent folder location
**Decided:** `~/Documents/GitHub/soundClaudio` holds labClaudio (labels), trackClaudio (djAdmin) and, later, crateClaudio (shelving).
**Why:** Marco's choice: keep it next to the other GitHub clones.
**Rejected:** `~/soundClaudio`, which the plan recommended because it is outside iCloud.
**Known risk:** iCloud syncs `~/Documents`. It has already caused "file only in the cloud" errors (Errno 11, dataless files) for the labels app.
Mitigations to keep in mind:
- keep `.venv`, `node_modules` and big data out of sync where possible;
- if errors come back, a folder whose name ends in `.nosync` is skipped by iCloud.
**Status:** folder created, nothing moved yet.

## 2026-12-15 — djAdmin and labels stay separate
Two repos (mrc107/djAdmin, mrc107/djadmin-labels). Labels is standalone and exposes api 1 (`/ping`, `/make`, …) for djAdmin. Breaking changes mean api 2.

## 2026-12-18 — Decisions from session "Posizione app djAdmin-labels" (details: HANDOFF-posizione-session.md)
- **soundClaudio is also the master website.** The djAdmin website (worker `djadmin`: `site/`, `worker/`, `wrangler.jsonc`) moves into its own soundClaudio repo, the hub that opens each app. The sub-repos attach as git submodules. **Why:** Marco wants one site from which every app is called.
- **crateClaudio is a web page on soundClaudio**, not a local app and not a monorepo with labClaudio. Only printing and BPM recording/saving call labClaudio on the Mac. **Why:** browsing needs only data; the printer, audio and local files exist only on the Mac. This supersedes the earlier "monorepo for lab+crate" recommendation.
- **GitHub:** rename djAdmin → trackClaudio and djadmin-labels → labClaudio; create private soundClaudio and crateClaudio. Not executed yet. **Why it's safe:** the Cloudflare build is bound to the repo id, not the name.
- **Nothing visible changes during the restructure.** Worker name `djadmin`, its URL and Access login, `/ping` app id `djadmin-labels`, port 8766 and LaunchAgent label all stay. **Why:** Marco asked for "100% sure nothing breaks"; renames come later as separate steps.
- **Deploy from the Mac (`wrangler deploy`) during the move** (recommended, waiting for Marco's explicit yes). **Why:** `cf` cannot point the existing build at another repo without recreating it, which would mean re-entering the secrets.
- **Spelling:** soundClaudio, trackClaudio, labClaudio, crateClaudio, always with a C.

## 2026-12-18 — Main session for soundClaudio
**Decided:** session `7fe50701-aef1-4b6a-8474-10fc98301049` (tagged project `soundClaudio`, section `main`) is the session that carries the reorganisation forward. Resume with `cd ~ && claude --resume 7fe50701-aef1-4b6a-8474-10fc98301049`, or through `cs`.
**Why:** Marco has two earlier sessions on the same work: `60e0731c` "Posizione app" and `78b1fe6e` "Shelving". Both wrote their handoffs here (HANDOFF-posizione-session.md and HANDOFF.md) and should be closed, so that only one session changes files.

## 2026-12-18 — Releases not in the Discogs collection (e.g. 38888133)
**Decided (Marco):** a release ID typed on the Arrivals page that is not in the Discogs collection is **not** added to Discogs.
- The app goes straight to making the label from the release data.
- The BPM check runs as usual: if every BPM is already known it says so, then makes the label.
**Why:** Marco wants labels before (or without) adding the record to his collection.
**Status:** not implemented.
- Today such a release gives 0 track rows: `rows_for_ids` and `cmd_run` only use collection instances.
- `/missing` returns it as `unknown`, which `app.html` ignores, so the page falsely says "all BPMs found", then "No PDF".

## 2026-12-18 — BPM by microphone is not accurate enough (proposal, not decided)
**Test (Marco):** two records played at 117 and 107 BPM. The mic analysis gave 123 (+5%) and 124 (+16%, the louder one).
**Proposal:** tap tempo (button or space bar) replaces recording as the main way to capture a BPM. Waiting for Marco's OK.

## 2026-12-18 — Reorganisation executed (pre-approved by Marco: renames, new repos, pushes after review, hub deploy, old build off)
- GitHub repos are now **mrc107/trackClaudio** (was djAdmin) and **mrc107/labClaudio** (was djadmin-labels). GitHub redirects the old names. New private **mrc107/soundClaudio** (hub) and **mrc107/crateClaudio**.
- **The website is deployed from the hub**: `npx wrangler deploy` in `~/Documents/GitHub/soundClaudio`, same worker `djadmin`, URL and Access login. Push-to-deploy (a GitHub Action, or Workers Builds on the hub repo) is a later step.
- **The old Workers build on trackClaudio is off** (auto-build and previews). trackClaudio no longer contains the site. **Why:** two deploy sources for one worker would overwrite each other.
- **Python environments** live in `~/Library/Application Support/labClaudio/venvs` (`venvs.py`). **Why:** iCloud offloaded and renamed them.
- **The Discogs token** is in the macOS Keychain, not in `~/.zshrc`.

## 2026-12-19 — Tap tempo and the BPM trust order (Marco: option a)
**Decided:**
- Tap tempo replaces mic recording as the main way to capture a BPM. The mic stays behind an "experimental" link.
- New order of trust (`bpm_store.RANK`): checked 8 › rekordbox 7 › beatport 5 › **tap 4** = deejay 4 › **mic 3** = manual 3 › field 2 › musicbrainz 1.
**Why:** Marco's test showed the mic off by 5–16% (123 for 117, 124 for 107). A Beatport, Rekordbox or corrected value must always beat a tap, and old mic values must be replaceable.
**Status:** not implemented (task 6).

## 2026-12-19 — Releases outside the collection ARE added to Discogs (replaces the 2026-12-18 "never added" decision)
**Decided (Marco):** a release searched by ID and labelled is added to the Discogs collection at the end of the Make-labels flow, after the user confirms in the last step, even if the BPM tap was skipped. Its locally saved BPMs then go into the Discogs BPM field.
**Also decided:**
- A BPM editor for releases that already have BPMs, or are in the collection without them: per track re-tap, re-scan (microphone), half, double, "played at 33" (a 45 rpm side played at 33⅓: ×0.741).
- Learning genre tempo check: learns from Marco's own entries (tap / typed / confirmed) and Rekordbox only; a style keeps every tempo group the data supports, including groups at half / double of each other (e.g. Dub ~70 and ~140).
- Tap page: "click here to tap with the space bar" when the embedded player has the keyboard; the Discogs vinyl tracklist is shown next to the player so titles can be compared before tapping.
**Status:** planned, waiting for Marco's OK on the task list.
**Status update (2026-12-19, overnight):** done — shipped in labClaudio v0.1.6 (add to Discogs at the end of Make labels, BPM editor, learned tempo guide, tap-page player + space-bar bar + tracklist).

## 2026-12-19 — Learned tempos only STOP a fold, never start one
**Decided:** the learned tempo guide (`arrivals/tempo_profile.py`) can only stop the built-in style rule from halving/doubling a BPM (a value near any learned guide of the track's styles is kept). It never starts a fold on its own.
**Why:** a first version that let learned tempos fold changed 391 printed BPMs (e.g. a Rekordbox Dub track 64 -> 128). With the stop-only rule, 9 rows differ from before, and all of them are keeps (values left as they are).

## 2026-12-19 — Per-style tempo check for mixed records (Marco 18a / 18b)
**Decided:** a release with several styles gets each style's own range: a tapped/typed BPM passes if it is near a learned guide of any of its styles (Marco 18b). A warning names the style with the nearest guide. The hint on the tap page shows up to 3 styles ("Usual: Deep House ~124 · Dubstep ~70").
**Also:** the Dubstep ~121 group is left as learned, no filtering (18a).
**Effect:** small-share styles now count for the check, so fewer warnings on mixed records.

## 2026-12-19 — Zero-margins label branch merged (D3)
**Decided:** the `worktree-labels-zero-margins` branch is merged into labClaudio main. In the conflict main's measured margins were kept (`MARGIN_L/R/T/B = 6.0/3.0/1.4/1.9 mm` in `wide89/release/make_labels_info89.py`), because the branch's zero margins would have overridden the measured printable area; the branch's other intent (right margin 3 mm) was already in main.

## 2026-12-19 — Discogs token: removed from shell history, not rotated (D1 / D2)
**Decided:** the token's copies were cleaned out of the shell history, leaving the app's own copy working (D1). The token is NOT rotated (D2: no). A backup of the old history sits in the overnight backup folder until Marco deletes it.

## 2026-12-19 — Service hardening and installer (items 19, 20, F4, F5)
- **Origin check narrowed:** only script.google.com, `<name>-script.googleusercontent.com` and the service's own page (127.0.0.1 / localhost on its port) are answered. `[integration] script_hosts` in `djadmin.toml` can pin the exact Apps Script sandbox host; `POST /collection/add` from a sandbox needs it pinned.
- **Collect progress streamed:** `arrivals.py collect` prints one result line per release, so the page shows "n of N done" while adding to Discogs. A 10-minute guard stops a quick retry from adding a second copy.
- **/ping CORS:** the djAdmin website may read `GET /ping` (version shown on the hub) and nothing else.
- **GUI installer venv:** the GUI installer uses the shared venv folder (`~/Library/Application Support/labClaudio/venvs`) like `setup.sh`, and asks "keep the current install / switch to this folder" when the service points at another checkout.

## 2026-12-20 — labClaudio repo split, new names, migration, public export
**Decided (Marco):**
- **Three repos.** Private `mrc107/labClaudio` renamed to **mrc107/labClaudio-dev** (current code, tests, docs; old releases up to v0.1.6 stay there). New private **mrc107/labClaudio-archive** holds historical and dev-only files (sandbox/, old make_labels_v*, labelprint*, wide89 preview/ruler tools, prototype); `labClaudio/ARCHIVE-INDEX.md` lists what went where. New **public mrc107/labclaudio** is filled ONLY by `installer/export_public.py` (allow-list `installer/public_allowlist.txt` + leak scan). Releases from v0.1.7 on are published there. `legacy/` is the current installer for macOS 10.13-14, not archive.
- **Personal data out of git.** records*.csv, bpm_overrides.csv, shelf_plan.csv and the index CSVs are untracked and git-ignored but stay on disk where the app reads them.
- **Old name "djadmin(-labels)" replaced** with umbrella + sub-app names: LaunchAgent `local.soundclaudio.labclaudio`, config `~/.config/soundClaudio/labClaudio/` (labclaudio.toml, discogs.yaml), venvs in `~/Library/Application Support/soundClaudio/labClaudio/venvs`, log `~/Library/Logs/soundClaudio/labclaudio.log`, repo config `labclaudio.toml`, module `labclaudio_config.py`, `Install labClaudio.app`, zips `Install-labClaudio-<v>.zip` / `labClaudio-<v>.zip` / `labClaudio-legacy-<v>.zip`. `/ping` says app `labClaudio` with `aliases: ["djadmin-labels"]`, api 1, port 8766 unchanged.
- **Migration is automatic** (setup.sh, GUI installer, legacy wizard via `migrate.py`): timestamped backups, old plist unloaded and archived, new one loaded. The code still READS the old paths as a fallback.
**Why:** a tester following the README could not install: dozens of near-identical files, instructions pointing to a non-existent `djadmin-labels.***` file, and an obsolete name. A public repo with only the current installer and a beginner README fixes that, and keeps collection data, token, e-mail and personal URLs out of public view (the leak scan enforces it on the export and on every release zip).
**Revert point:** `~/Backups/soundClaudio_20261220_prerename` (bundles of all 4 repos + HEADs, data, old config + plist).

## 2026-12-21 — Standalone Mac app first, then leave Google
**Decided (Marco):**
1. **labClaudio becomes a standalone macOS app first** (its own window, Dock icon, bundled Python; recommended approach: pywebview/WKWebView around the existing local server). The Google move comes after.
2. **Later, move trackClaudio off Google into the app:** SQLite instead of the Sheet, the app's own background job instead of Apps Script, Gmail over **IMAP with an app password** (Keychain) instead of GmailApp, drafts over IMAP. Run old and new side by side 2–3 weeks before switching Apps Script off; the Sheet stays as a read-only archive.
3. **The Inbox must stay usable from the phone.** So the Google move keeps (or adds) a small web/sync piece; a Mac-only design is rejected.
**Why:** one app on the Mac, no Google quotas or Apps Script limits; IMAP works with any mail provider and avoids Google's verification for restricted Gmail access if the app is ever sold (inferred, to check). Phone use is a must for Marco.
**Open:** who the app is for (just Marco vs tester/customers: decides the $99 Apple signing account); whether the server keeps running when the window is closed.

## 2026-12-22 — Tracker into the app: the answers
**Decided (Marco):**
1. **Phone access via the phone-sync design:** the Mac pushes a snapshot of the open cards to the Cloudflare worker; phone decisions queue there and the Mac pulls and applies them (outbound only, no tunnel). Task T10 is part of the phase. A Mac-only gap is rejected, as on 2026-12-21.
2. **"Nuovo totale" step: paste by hand first.** The app shows the mail text, Marco pastes the JSON the AI returns. An `Extractor` interface keeps room for the `claude` command or an API key later. The AI only extracts rows; matching and writing are plain tested Python.
3. **Versions:** the current app ships as labClaudio **0.2.0**; the tracker and the rename to soundClaudio.app ship as **0.3.0**.
4. **Gmail app password:** Marco will create it when the IMAP spike (T0b) needs it.
5. **Nav label for the section: traClaudio** (repo stays trackClaudio).
**Why:** the old Apps Script stays frozen as a safety copy; the cloud task cannot read the app's database, so it needs a replacement that always works.
**Open:** the go for the first wave (T0a export, T0b IMAP spike, T1 SQLite store, T3 JS fixtures, T11 rename) and where `tracker.db` lives (proposal: `~/Library/Application Support/soundClaudio/`, not iCloud).

## 2026-12-22: iPhone triage page + public QR scan page
- Phone: the Inbox (`site/index.html`) gets a phone layout, home-screen manifest, and orders from touch devices are draft-only (`api_act(id, action, draftOnly)`; a UI safety net, not a security control; takes effect after `deploy-tracker`).
- QR: one QR label per record, QR holds `<base>/s/<random token>` (never the Discogs id, so the collection cannot be enumerated). Public page shows label, artist, title, BPM per track only. Data is pushed from the Mac (`scan_push.py`, key in Keychain `soundclaudio-scan-push-key`, Cloudflare secret `SCAN_PUSH_KEY`); the Mac copy stays the truth.
- Deployed worker `djadmin` version f8ab0eb6 (rollback cb649c3c) with KV `SCAN` (e66fbe59...). Access bypass for `/s/*` could not be created (token lacks Access edit; app list shows only the Worker-type app). OPEN: separate public worker vs own domain.
- Printed URLs must keep working forever: base address is one setting (`[scan] base_url`); the old address must redirect if it ever changes.

## 2026-12-24: everything in teal (Marco)
- **Decided:** one accent for the whole product, teal: dark `#5CD0C8` (ink `#08201F`, soft `#133A3A`), light `#0B6B6B` (ink white, soft `#DCEFEE`). It replaces the website's one purple and the three section colours (labels indigo, tracker teal, shelving plum) in labClaudio (`nav.css`, `sound.css`, `app.html`, `setup.html`, installer page, `shelf-digital.js` soft colour).
- **Why:** Marco chose teal after seeing the purple vs teal mock. **Checked:** contrast of teal on the dark ground 9.8:1, white on `#0B6B6B` 5.6:1 (DESIGN.md numbers), hub 56/56 and labClaudio 535 + 93 JS tests pass. **Not checked:** the running app on screen (service not restarted), teal vs the green "ok" status (status always has icon and word).

## 2026-12-24: UX-REVIEW.md is the source of truth for design (Marco)
- **Decided:** `UX-REVIEW.md` rules on pages, names, logos and images, welcome text, install flow and the order of design work, in the Mac app and on the website.
- **Replaces:** the nav name **traClaudio** (2026-12-22, point 5) and the section name **claudiOrg** (`docs/PLAN-soundclaudio-app.md`). What users read becomes **Collection, Print, Shelves, Shops, Settings**; **soundClaudio** is the only brand.
- **Does not change:** repo names, addresses (`/shelves`, `/tracker`), code and file names, the bundle id. Teal and the type scale stay in `labClaudio/DESIGN.md`; where it disagrees with `UX-REVIEW.md`, the review wins.
- **Why:** a new user cannot guess the Claudio names, "label" and "arrivals" each mean three things, and several sessions were working from different design notes.
- **Read as (inferred, Marco can correct):** the website's hub cards follow the same names, so the card asked for as "claudiOrg" is titled "Shelves".

## 2026-12-24: app icon B (Marco)
- **Decided:** the app icon is a record above the row of BPM dots, one dot teal. Files: `docs/design/app-icon.svg`, and a simpler `app-icon-small.svg` for 16 and 32 px.
- **Rejected:** A (record with a C: looks like many music apps) and C (record with a printed label: too busy when small). Drafts: `docs/design/icon-directions.html`.
- **Open:** the mark in the app's top bar is still the record with the C; bring it in line with the tab icons (plan B4).

## 2026-12-24: the shared read-only site is the app's own Shelves page (Marco)
- **Decided:** friends see labClaudio's Shelves page without the controls that edit. `viewer/page.py` builds it from `arrivals/ui/shelves.html` at every export. Details: `viewer/README.md`.
- **Rejected:** a separate design for the shared site (built first, set aside in `~/Backups/viewer_own_design_20261224/`).
- **Why:** one page to maintain, and friends see what Marco sees.
- **Not shared:** BPM source, the Rekordbox column, orders, prices. (Date added is shared since later the same day.)

## 2026-12-24: Shelves layout: filters, covers, table, player bar (Marco)
- **Decided:** Releases and Tracks show filters at the far left, then the covers (they grow in the middle while scrolling, like the Dock), then the table with **Date added** and narrower columns. Filters and covers hide with a button. A click opens a player bar at the bottom, not a second table.
- **Crates stays as it was**, side panel included; only its covers got the same effect, and its player is in the bottom bar.
- **Both** the app and the shared website, on Mac, Windows and iPhone.

## 2026-12-24: Shelves details, after the new layout (Marco)
- **App and shared site:** every table row links to its Discogs release; the crate code in a row opens that release in its crate; on phones a whole shelf fits the width (pinch to zoom).
- **App only:** tighter tables with a Columns menu, Cat# and Genre columns; in an open crate the BPM filter sits in the bottom panel beside each track's own BPM, not in the Releases table (which only had an average).
- **How:** the shared page has the class `shared` on `<body>`; the app-only parts check for it.

## 2026-12-24: Collection table and the word "Tip" (Marco)
- **Collection:** small covers; Artist, Title, Record label, Cat# and Year in their own columns; every column sorts. Players sit below the print queue: None, Single or Multiple (at most 5, the latest selected).
- **New releases:** "Picked for you" is called **Tip** again, with the same star and colour. This replaces the name in `UX-REVIEW.md`.
- **Mail:** a dropped Gmail connection is reopened and the read is tried once more; changes in Gmail are never retried.

## 2026-12-24: The website mirrors the app, read-only (Marco)
- `soundclaudio.uovo.cc` shows the app's own Collection, Shelves and New releases pages at the app's own addresses, without the parts that edit, print or buy.
- **Not mirrored:** Print and Settings (only editing); Orders, Deliveries, Shop bills, Shop settings (private).
- **New releases has its own switch, `news`.** Someone with only `collection` cannot open the page or its data. Friends get it only after Claudio agrees.
- **Left out of the news on purpose:** mail text and links to mails, notes, what was ordered, skipped or wished for, private Dropbox clips.
- The whole collection is online now, also the few records without a crate (before: only records on a shelf).

## 2026-12-24: The README is for users, developers have their own page
- **Reader:** someone with no technical background, who either got an invitation to the website or wants the app for their own collection.
- **Order of `README.md`:** what it is, website or app (one table), use the website, install the app, first label, what each tab does, privacy, problems. No Terminal in it.
- **Moved to `docs/DEVELOPERS.md`:** install from source, repositories, deploys. Nothing was dropped except text that was out of date.
- **One place per explanation:** the README gives a short version and links to the full guides in the public app repo.
- **When the next app version is out:** remove the "In 0.3.1" column with the old tab names from `README.md`.

## 2026-12-24: One address for everything (Marco)
- **`soundclaudio.uovo.cc`** is the read-only hub: `/` start page, `/shelves`, `/collection`, `/news`, and `/get` with the README and the installers.
- **News** is the website's name for the app's Shops tab, because only New releases is shared there. In the app the tab stays **Shops**: it also has orders and bills.
- `/get` is part of the same site and is built from `README.md` at every export, so the README stays the only copy to edit. This replaces the planned `get.uovo.cc`.
- **Its buttons are live:** the page asks GitHub for the latest stable release each time it opens. If GitHub does not answer, the buttons open its download page.

## 2026-12-24: The whole website is public (Marco)
- Marco shares the link with a few friends, but anyone who has it can read Collection, Shelves and News. News has Claudio's OK (Marco, 2026-12-24).
- The site stays read-only, and search engines are asked not to list it.
- **Email-code login is not needed for now.** Its open points, if the site closes again: the login code is kept behind the `OPEN` switch, and the account's other login rules must be checked first.

## 2026-12-24: New look, stage 1: tidy, cover wall, one player, one search (Marco)
Chosen from ten prototypes (`docs/design/alternatives/`): first 4A "Tidy" with the cover wall of 4B, then 1A "One desk", and 5A "Tempo map" later as a page of its own.
- **A click plays, only the tick box selects.** The None / Single / Multiple players in Collection are gone.
- **The player is independent:** it goes on when you change tab, in the app and on the website. How: `labClaudio/DESIGN.md`, section 5.
- **Collection has three views:** Covers, Flick (turning sleeves as in a crate) and List.
- **BPM:** ready-made ranges and a custom one, plus "±8 %" and "45s at 33, ±8 %". 33⅓ instead of 45 is −25.9 %.
- **What next?** in Shelves: what mixes with a chosen track, by tempo and style. Pairings the DJ marked are highlighted and always come first.
- **One search box** in the top bar. Collection and News are two separate lists, so nobody takes a record in a shop for one on the shelf.
- **The public start page may load cover pictures from the shops.** Those shops then see the visitor's address, as they already do on News.
- **Good pairings are not on the public site** until Marco says so.

## 2026-12-24: One layout, three looks to choose from (Marco)
Marco wanted to keep the old look, Tidy and the others side by side. Two full layouts would mean building and testing every change twice, so:
- **The layout is one** (Tidy). One desk and the Tempo map come later as pages, not as themes. *Replaced on 2026-12-25 (last entry): this point was Claude's reading, not Marco's wish.*
- **The look is a choice** in Settings and at the bottom of the start page: **Standard** (as before, light or dark like the computer), **White label** (always light), **Booth** (always dark). It is kept per browser, so a visitor of the public site chooses for themselves.
- The first one is called Standard and not Current, because "Current" reads as "the one chosen now".
- `labClaudio/arrivals/ui/looks.css` may only hold rules about a chosen look: Standard cannot change by accident (a test checks it).

## 2026-12-24: A demo copy to hand to a friend (Marco)
- **The app with Marco's records in it; mail, orders and Discogs are off.** Every button stays visible, greyed out, and the server refuses the calls as well.
- **It works by a list of what is allowed** (`labClaudio/demo.py`), so anything new is off in the demo until someone adds it.
- **In it on purpose:** orders with prices and the weekly bill totals. **Never in it:** mail addresses, mail text, links to mails, notes, private share links, prices a shop gave only by mail, logins, scan codes. `demo/build_demo.py` stops when it finds one.
- **It lives apart** (own name, port 8777, own folder), so a friend who has the real app keeps their own data, Rekordbox and passwords.

## 2026-12-24: Bandcamp stays logged in (Marco)
- **The Mac app keeps the Bandcamp login** after the cart window or the app is closed. Every other site is still forgotten when the app starts (`labClaudio/macapp/webdata.py`). **Why:** Marco asked not to log in each time. To end it, log out in the Bandcamp cart window.

## 2026-12-25: Layouts to choose from; Shelves belongs to Collection (Marco)
- **Decided:** the old layout, Tidy (4A), One desk (1A) and the Tempo map (5A) must all be available to choose from, not only colours. Replaces "The layout is one" of 2026-12-24.
- **Decided:** Shelves is a section of Collection: the same records, seen another way. It ends the two separate tabs of 2026-12-24.
- **Decided:** the Tempo map is a page inside Collection, and it is there in every layout.
- **Decided:** layouts are Classic, Tidy (default) and One desk, chosen beside the look. All use the single player; None / Single / Multiple does not come back.
- **Decided:** YouTube is the default player, with a switch to Bandcamp when the record is there too. **Why:** YouTube can say when a track ends, Bandcamp cannot, and 93 % of the records have a video. Replaces "Bandcamp first".
- **Decided:** a queue: Playing next, "Play next" and "Add to queue" on releases and tracks, reordered by drag and drop.
- **Decided:** soundClaudio does no ad blocking; what a visitor's own browser does is their choice.
- **Plan:** `docs/PLAN-new-look.md`, all five stages approved. Pushes, deploys and releases still need a yes each.

## 2026-12-26: Order mail subject (Marco)
- **Decided:** the subject of an order mail is `Artist - Title // Label || Cat#`, and the orders page lists the expected arrival date.
- A part nobody knows is left out, never guessed. **Why:** it goes to a shop.
- Before sleeping Marco approved commit, push and deploy of the night's work, to test afterwards. No app release.


- 2026-12-26: App data (covers, caches, records files) lives outside iCloud, in Application Support. Why: iCloud evicted files and made exports crawl. Copied, not moved.
