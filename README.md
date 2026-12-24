# soundClaudio

**soundClaudio looks after a vinyl collection: it prints labels with the BPM of every track, shows which crate each record is in, and lets you listen before you pick or buy.**

It is made for record collectors and DJs who keep their collection on [Discogs](https://www.discogs.com). There are two ways to use it.

| | The website | The Mac app |
|---|---|---|
| **For** | Browsing and hearing Marco's collection | Managing **your own** collection |
| **Works on** | Any computer or phone with a browser, Windows too | Mac only (macOS 12 or newer; [older Macs](#older-macs)) |
| **Install** | Nothing | About 5 minutes, no Terminal |
| **You need** | An invitation from Marco | A free Discogs account |
| **Can you change things?** | No, it is read-only | Yes |
| **Start here** | [Use the website](#use-the-website) | [Install the Mac app](#install-the-mac-app) |

**On this page:** [Use the website](#use-the-website) · [Install the Mac app](#install-the-mac-app) · [Make your first label](#make-your-first-label) · [What each tab does](#what-each-tab-does) · [Your data and privacy](#your-data-and-privacy) · [Update, repair, uninstall](#update-repair-uninstall) · [Problems and fixes](#problems-and-fixes) · [Words used here](#words-used-here) · [For developers](#for-developers)

---

## Use the website

1. **Ask Marco for an invitation.** He adds your email address. Without it the site says it is not open to your address.
2. Open **<https://soundclaudio.uovo.cc>** and log in with that address.
3. Pick a tab at the top:

| Tab | What you can do |
|---|---|
| **Collection** | Search and sort every record. Click one to hear it. |
| **Shelves** | See the shelves crate by crate. Open a crate, or list all releases or tracks and filter them, for example by BPM. |
| **Shops** | Hear new releases from record shops. You see this tab only if Marco opened it for you. |

You can't break anything: the website has no buttons that change, order or print. It is a copy that Marco refreshes, so it can be a little behind his app.

---

## Install the Mac app

### Before you install

- **A Discogs account** with your records in its *Collection*. Free at <https://www.discogs.com>.
- **A BPM field on Discogs**, where the app keeps each track's tempo. On discogs.com open *Collection > Customize > Add Field*, name it `BPM`, type *text*.
- **A label printer**, if you want to print: 89 × 36 mm (recommended) or 51 × 29 mm labels. Without one you still get PDFs.

### 1. Download

Open **<https://github.com/mrc107/labclaudio/releases/latest>** and, under *Assets*, take the file for your Mac. To check your Mac: Apple menu > *About This Mac*.

| Your Mac | File |
|---|---|
| **Apple chip** (M1 or newer) | `soundClaudio-app-<version>-arm64.zip` |
| **Intel** | `soundClaudio-app-<version>-x86_64.zip` |

You don't need the other files or the green *Code* button.

### 2. Move it to Applications

Double-click the zip, then drag **soundClaudio** into your **Applications** folder.

### 3. Open it, and confirm once

macOS stops the app the first time, because it isn't signed with a paid Apple certificate.

- **macOS 15 or newer:** double-click the app and press **Done**. Open *System Settings > Privacy & Security*, scroll down and press **Open Anyway**.
- **macOS 12 to 14:** right-click the app and choose **Open**, then **Open** again.

### 4. Connect Discogs

The welcome page asks for two things:

1. **Your Discogs token**, a code that lets the app read your collection. Go to <https://www.discogs.com/settings/developers>, press **Generate new token**, copy it and paste it in the app.
2. **Your label size.** Take 89 × 36 mm unless your printer uses the small labels.

Press save, and your collection opens. More detail on each step: [the full app guide](https://github.com/mrc107/labclaudio/blob/main/docs/app.md).

### Older Macs

Before macOS 12 (from 10.13), use the installer `Install-labClaudio-<version>.zip` from the same download page. [Step-by-step guide](https://github.com/mrc107/labclaudio#readme).

---

## Make your first label

1. In **Collection**, tick a record.
2. Press **Make labels**.
3. **If a BPM is missing**, tap along to the record with the space bar, or type the number. You can also skip it.
4. The label opens as a PDF. Print it at **100 %** (*Actual size*), never "fit to page".

---

## What each tab does

These are the tabs of the Mac app. **Version 0.3.1 still has the old names**, shown in the second column; the new names and some details below come with the next version.

| Tab | In 0.3.1 | What it is for |
|---|---|---|
| [Collection](#collection-find-and-hear-your-records) | Labels | Find and hear your records, pick the ones to label |
| [Print](#print-make-the-labels) | Labels | Fill in missing BPMs and print |
| [Shelves](#shelves-know-where-each-record-goes) | claudiOrg | Know which crate each record goes in |
| [Shops](#shops-follow-new-releases-and-orders) | traClaudio | Hear new releases, follow orders and bills |
| [Settings](#settings) | *Discogs setup…* in the app's menu | Discogs token and label size |

### Collection: find and hear your records

- Search the whole collection, or click a column heading to sort by it.
- Click a record to load its player.
- Filter for records without a label, or with BPMs missing.
- **Add records** takes Discogs links or numbers, also for records you haven't added on Discogs yet.
- **Edit** corrects a BPM.

### Print: make the labels

- Each label shows artist, title, record label, year, a QR code to the Discogs page and a BPM scale.
- Missing BPMs come from Rekordbox if you use it. Otherwise you tap, type or measure them with the microphone (experimental, less precise).
- BPMs are also saved to your Discogs collection.
- Labels come out in shelf order, so you can file as you peel.

### Shelves: know where each record goes

- Describe your shelves once: how many, their shape, and how many records fit in a crate. The app proposes a place for everything.
- See it as **Crates** (a map), **Releases** or **Tracks**.
- Filter, for example tracks between 88 and 92 BPM, and move those records to another crate together. Nothing moves until you confirm, and you can undo the last move.
- [Full Shelves guide](https://github.com/mrc107/labclaudio/blob/main/docs/claudiorg.md)

### Shops: follow new releases and orders

Optional. It reads the mails your record shops send to your Gmail.

- **New releases:** listen to previews, then order, add to the wishlist or skip.
- **Orders** and **Deliveries:** what is coming and what has arrived.
- **Shop bills:** check a shop's total against what you ordered.
- **Shop settings:** connect Gmail and list your shops. Gmail needs an *app password*, a separate code you make in your Google account; the page explains how.

**Order** writes a draft mail to the shop unless you switch it to send straight away. For web shops it opens their page.

### Settings

Your Discogs token and label size. Everything the app can do, in detail: [the user guide](https://github.com/mrc107/labclaudio/blob/main/docs/user-guide.md).

---

## Your data and privacy

- **Your records, BPMs and settings stay on your Mac**, in the folder `labClaudio` in your home folder. The app itself holds no data.
- **What goes to Discogs:** the BPMs you save, and records you choose to add to your collection.
- **What the app contacts:** Discogs, plus services for BPMs, previews, fonts and updates. Gmail and shop pages only if you connect Shops.
- **Your token and Gmail password are never shown again** after you save them, and never leave your Mac except to log in to Discogs or Gmail.
- **Before it changes a data file, the app keeps a dated copy.**

---

## Update, repair, uninstall

- **Update:** the app tells you when a new version is out. Download it and replace the old app in Applications. Your data stays.
- **Check or repair:** in the menu next to the Apple menu, choose *soundClaudio > Check setup…*.
- **Uninstall:** turn off *Keep soundClaudio running in the background* in the same menu if you had turned it on, quit, then move the app to the Trash. Keep the `labClaudio` folder if you may come back.

---

## Problems and fixes

| What you see | What to do |
|---|---|
| **Website:** "This page is not open to your address" | Log in with the address Marco invited, or ask him to add yours |
| **Website:** a page stays empty | Reload it: your login may have ended |
| macOS says the app can't be opened or verified | Follow [step 3](#3-open-it-and-confirm-once) |
| The app says it is for another kind of Mac | You took the other chip's file: download the other one |
| Discogs does not accept the token | Generate a new one and paste the whole code |
| BPMs are not saved to Discogs | Check that your collection has a text field called `BPM` |
| Labels print too small or shifted | Print at 100 %, with the paper size of your labels |
| A preview does not play | Some shops only play clips on their own site: use the link on the card |
| Something else | *soundClaudio > Report a problem…* saves a file on your Desktop, without passwords or tokens. Send it to Marco |

---

## Words used here

| Word | Meaning |
|---|---|
| **BPM** | Beats per minute: how fast a track is |
| **Crate** | One box or slot of a shelf |
| **Release** | One edition of a record on Discogs. Its number is in the page's link |
| **Token** | A long code that lets the app use your Discogs account. Keep it private, like a password |
| **labClaudio** | The app's old name. You still see it in file and folder names |

---

## For developers

Installing from source, tests, repositories and deploys: **[docs/DEVELOPERS.md](docs/DEVELOPERS.md)**. The website's build: [viewer/README.md](viewer/README.md).

## Licence

The hub code (`site/`, `worker/`, `tests/`) is under the MIT licence: see [LICENSE](LICENSE). The submodules are separate repos: see each repo for its own licence.
