# UX review of soundClaudio 0.3.0: pages, names, images, install

**Status: decided. Marco made this file the source of truth for everything design related on 2026-12-24** (see `DECISIONS.md`). Colour and type values stay in `labClaudio/DESIGN.md`; where the two disagree, this file wins.

2026-12-24. For vinyl DJs and collectors. Bugs and screens of the earlier check are in `REVIEW.md`.

**Tested:** the finished `soundClaudio-app-0.3.0-arm64.zip` from `labClaudio/dist`, run twice on spare ports: as a new user with nothing set up, and with a copy of Marco's data. The live service (still 0.2.1), the Sheet and the mailbox were not touched.
**Not tested:** the app's own window (it ran without one), the Intel version, a real Discogs login in the new-user copy, real shop mail, a real iPhone.
**Confirmed** unless a line says inferred.

---

## 1. Fix in 0.3.1

0.3.0 was published while this was being written, so customers can already meet these. The Intel app was missing from the draft at 07:18; it is in the published release.

| # | Problem | Where | Fix |
|---|---|---|---|
| 1 | **Every new customer is offered Marco's own shelves.** "Keep my current shelves (owner layout)" shows for everyone. Pressing it as a new user saved units A 5x2, B 4x4, C 1x4. | `arrivals/ui/shelf-setup.html:57`: `display:grid` beats the `hidden` attribute | Add `[hidden]{display:none!important}` to `sound.css` and to the pages with their own styles |
| 2 | **Buttons show that should be hidden.** "Add them" and "Not now" appear before any mail was checked, and "Back" on step 1 of the shelf setup. | same cause, tracker and shelf setup | same fix |
| 3 | **Hidden Discogs messages and oval BPM dots** are in this build too. | `app.html:223`, `app.html:94` | See `REVIEW.md` |
| 4 | **No app icon.** The Dock and Finder show a generic one. | `installer/build_mac_app.py` sets none | Icon B, `docs/design/app-icon.svg`, as `macapp/soundClaudio.icns` |
| 5 | **A new user gets programmer text.** Making a label without a login says "set discogs.user in labclaudio.toml … or DISCOGS_USER". Collection prints a web address to copy instead of a button. | Make labels, Collection | "Connect Discogs first" with a button to the setup page |
| 6 | The "Get started" box touches the left edge of the window. | News page | Same side margin as the list |

## 2. How to split the app into pages

**Today: 3 tabs with 14 screens behind them, and two rows of navigation.** The main problems:

- **Two lists of the same records.** Labels > Collection and claudiOrg > Releases have different columns, filters and buttons. You must know which one can do what.
- **"Arrivals" means three things:** pasting Discogs links (Labels), checking a delivery (traClaudio), and a crate for unfiled records (claudiOrg).
- **Settings live in four places:** the setup page, traClaudio > Settings, claudiOrg > Edit layout, and the Mac menu.
- **The rows of buttons change from page to page.** "Orders" is on News only; it is missing on Arrivals, Weekly totals and Settings.

**Decided: 5 tabs, each with one job.**

| Tab | Its one job | What moves in |
|---|---|---|
| **Collection** (start page) | Find any record and see what it still needs | Labels > Collection, claudiOrg > Releases and Tracks, "New arrivals" as an **Add records** button |
| **Print** | Turn the chosen records into labels | Print queue, BPM tapping, 33/45 question, PDF |
| **Shelves** | See which crate a record is in, and move it | Crate map, move, undo |
| **Shops** (off until switched on) | Decide on new releases, follow orders, check deliveries | News, Orders, Arrivals, Weekly totals |
| **Settings** | Everything you set once | Discogs, label size, shelves, Rekordbox, shop mail, background, data folder, help |

Every list row then offers the same four actions: **Add BPM, Print, Move, Buy digital.**

**Why Shops is optional:** it needs a Gmail app password and shops that send mailings, and it speaks of "Claudio's weekly nuovo totale" and "ordino". Most customers will not need it on day one (inferred). Show Weekly totals only for shops that send such a bill.

**The start page should answer "what next?"** with three lines from data the app already has. In your collection: *446 records miss a BPM · 1,475 have no label · 10 have no crate.* Each line opens the filtered list.

## 3. What to call things

Rule: the name says what you get. "Claudio" names are fun, but a new user cannot guess them. Keep **soundClaudio** as the only brand.
This replaces two earlier decisions (nav names traClaudio and claudiOrg). It covers what users read; repo names, addresses and code names stay as they are.

| Now | New name | Why |
|---|---|---|
| labClaudio, Labels | **Print** | For a vinyl buyer, "label" means the record label. The app uses the word for record labels, stickers and Gmail labels |
| claudiOrg, crateClaudio | **Shelves** | |
| traClaudio, trackClaudio, djAdmin | **Shops** | "traClaudio" and "trackClaudio" differ by two letters |
| News, Inbox | **New releases** | |
| Arrivals | **Deliveries** | Ends the three meanings |
| Weekly totals, nuovo totale | **Shop bills** | |
| New arrivals (paste links) | **Add records** | |
| New arrivals (crate) | **To file** | |
| Bin | **Skipped** | The button is called Skip |
| Done | **Ordered** | |
| Tip | **Tip** (was "Picked for you") | Marco, 2026-12-24; star and colour stay |
| Label on file / No label yet | **Label made / Not made** | "On file" is office language |
| Column "Label" | **Record label** | |
| Unit, cube, crate, section | **Shelf** and **Crate** only | Four words for two things; also drop the second number ("cube 27") |
| Record and compute | **Add BPMs** | It opens tapping, not recording |
| Re-scan, Scan (microphone) | **Listen (experimental)** | "Scan" suggests the QR code |
| Source "checked" | **Confirmed by you** | |
| Draft (button in the player) | **Order writes a draft** | |
| Classic pages | remove | |

Keep "Discogs token" and "app password": people must find those exact words on the Discogs and Google pages.

## 4. Logos and images

**What exists:** a good record mark with a C, three section marks, and a crate drawing on the empty Shelves page. The shelf setup draws your crates live, which is the best screen for a beginner.
**What is wrong:**
- Two logos: the record, and three circles next to "labClaudio".
- Three icon styles on one screen: section marks, emoji on the page buttons, line icons on Order, Wishlist and Skip.
- At 14 px the marks for Labels and traClaudio look the same: a record with a small rectangle.
- No photo or cover in any first-run screen, in Collection or in the README.

**What to make, most useful first:**

| # | Image | Where |
|---|---|---|
| 1 | App icon: the record above the row of BPM dots (B, chosen by Marco 2026-12-24; `docs/design/app-icon.svg`) | Dock, Finder, download page |
| 2 | Photo of a printed label on a sleeve | Top of the README, welcome screen |
| 3 | "How to read your label": arrows to the BPM dot, the ±8% line and the 33 rpm line | After the first label, README |
| 4 | The two label sizes, drawn in true proportion | Setup. Today they are only text |
| 5 | Screenshot of the Discogs token page with one arrow | Setup |
| 6 | Screenshot of "Open Anyway" in macOS | Download page, until the app is signed |
| 7 | Ready-made shelves to click: 2x2, 4x2, 4x4, 5x5, one crate | Shelf setup, instead of typing columns and rows |
| 8 | Record covers in the Collection list | The covers are already downloaded for Shelves |

One icon style: simple line icons everywhere, no emoji. Tabs: record, sticker, crate, envelope, gear.

## 5. Install and instructions

**Today it takes about 14 steps to a first label** (Mac app, macOS 15): choose 1 of 10 files, unzip, move, open, blocked, System Settings, Open Anyway, Discogs site, make a token, paste and check, choose a size, create a BPM field on Discogs, find a record, make the label.

**Goal: 5 steps.**
1. **Download.** One button for new Macs, a small link for Intel.
2. **Drag** soundClaudio into Applications (a disk image with an arrow).
3. **Open it.** With a signed app there is no warning.
4. **Sign in with Discogs.** The Discogs page opens, you press Authorize. No token to copy. Discogs offers this kind of sign-in as far as I know; check it first.
5. **See your first label.** The app shows your five newest records; click one and its label appears. Ask for the size only when printing.

**What to change on the way there:**
- **One product, one installer.** The release has "Install-labClaudio", "labClaudio", "labClaudio-legacy" and "soundClaudio-app". The README calls the old installer "the main way". Make the Mac app the main way and move the rest to an "Older Macs" page (the app needs macOS 12).
- **Setup has no "later" button.** Without a token you can only leave through the tabs, into error messages. Add **Look around with sample records**.
- **Say it in the app when the BPM field is missing.** The Mac app's setup page does not mention it.
- **Shop setup repeats itself.** Its first screen has 449 words and says "add your Gmail password" in four places. Show one step at a time: shop, mail, test.
- **Shorter instructions.** Eight guides hold 11,900 words. Keep one page with pictures: Install, First label, Shelves, Problems. Put uninstall, checksums and file locations on a second page.

**Words for the welcome screen:**
> **Welcome to soundClaudio**
> See the BPM of every record, print it on a label, and know which crate it is in.
> [Sign in with Discogs]  [Look around with sample records]

## 6. Order of work

| Step | What | Size |
|---|---|---|
| 1 | Section 1, as 0.3.1 | small |
| 2 | Names and one navigation row; no page moves yet | small |
| 3 | App icon, label photo, label-size drawings, "how to read your label" | small to medium |
| 4 | One Settings page, Shops switched off by default, start page with three numbers | medium |
| 5 | Merge the two record lists | large |
| 6 | Discogs sign-in, disk image, signed app | medium, plus the Apple fee |

Step 2 before step 5: names are cheap to change and show whether the five tabs make sense to people.

**How to check it:** ask three DJs who have never seen it to install it and print one label, without help. Write down where they stop. That is worth more than another review.

## Confidence

- Section 1: 95%. To reach 100%: open it in the real app window and on an Intel Mac.
- Sections 2 and 3: 80%. To reach 100%: show five DJs the tab names and ask what they expect behind each.
- Sections 4 and 5: 85%. To reach 100%: confirm the Discogs sign-in, and watch one first install.
