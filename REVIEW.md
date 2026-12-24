# Review of soundClaudio, 2026-12-24

Scope: labClaudio (labels, BPM), claudiOrg (shelves), the website and phone Inbox, install and first run.
Audience chosen by Marco: vinyl DJs and collectors. Order of attention: labels, shelves, inbox, install.

How it was checked: code reading, the running service (0.2.1) in a headless Chrome at 1440x900 and 390x844 with every write blocked, the website files with made-up data, and the public pages of two competitors. No code, data or deployment was changed.
Not checked: a real iPhone, the Mac app window, the live website behind the login, a printed label, the tracker with real mail.

**Confirmed** = seen on screen, in an API answer or in the code. **Inferred** = my reading.

---

## 1. Bugs to fix before 0.3.0 goes out

The 0.3.0 zips were being built while this was written (`labClaudio/dist`, 06:07). Bugs 1 and 2 are also in the public 0.2.0.

| # | What happens | Where | Fix |
|---|---|---|---|
| 1 | **Discogs save messages never show.** "Saved", "failed" and "not in your collection" are written into a box that is always hidden, so a failed save looks like a success. Confirmed: computed style is `display: none`. | `labClaudio/arrivals/ui/app.html:223` | Remove `.notes` from that rule (left over from the prototype) |
| 2 | **BPM dots are drawn as large ovals** (26x22 px instead of 7x7). The wide rows push "Label status" and "Shelf" off the screen at 1440 px. | `app.html:94`, clashes with `.f` at `app.html:189` | Rename one of the two `f` classes. With the padding removed, "Label status" is visible again; "Shelf" still needs about 57 px |
| 3 | **traClaudio on the Mac stays on "Loading the crate…".** The service started at 03:55, before the newer pages. It answers 404 for six of their script files. | running service | Restart it: `launchctl kickstart -k gui/$(id -u)/local.soundclaudio.labclaudio` (`-k` stops it first). Not done, so the cure is inferred |
| 4 | **On a phone the Inbox player is below the screen.** The row of page buttons does not wrap, so the page becomes 591 px wide on a 390 px phone. Arrivals and Totals have the same row (497 px). | `site/index.html:86`, `site/arrivals.html:17`, `site/totals.html:17` | Add `flex-wrap:wrap`, as `site/settings.html:16` has. Tried on the Inbox: width back to 390, player visible. Chrome phone emulation only |
| 5 | **Collection filter counts are wrong until you search.** "BPM missing 42" is really 446, "No label yet 77" is really 1,475. Only the first 99 releases are counted. "Shelf order" also sorts only those. | `app.html:337`, `app.html:859-860` | Load the whole collection when a filter or sort is pressed, or take the counts from the service |
| 6 | **The tempo check gives wrong advice for some styles.** Drum n Bass at 174: "looks double", save 87. Hip Hop at 92 and Ambient at 95: "unusual". | `labClaudio/arrivals/tempo_profile.py` | See section 2 |
| 7 | **White text on teal is unreadable** in dark mode on "Click here to tap with the space bar": contrast 1.86:1, the minimum is 4.5:1. | `app.html:162` | Use `var(--accent-ink)` (9.15:1) |

Tests did not catch 1, 2, 4 and 7 because they are visual. One screenshot test per page at two sizes would.

## 2. Why the tempo check is wrong

It learns mostly from Rekordbox values, and every style on a record gets every BPM of that record.
- Drum n Bass: 75 of your tracks sit at 80-90 and 58 at 160-180. It learned only 85.
- Hip Hop learned 122.6, although 31 of your 80 tracks are at 84-105.
- Ambient learned 128.9 and Downtempo 128.2.

Suggestions: let a style have a fixed "both half and double are fine" setting (Drum n Bass, Jungle, Dubstep), and give less weight to records that carry several styles.
The same split affects the shelves: a BPM filter of 170-178 misses the Drum n Bass stored at 85-89. A "match half and double too" tick box would fix that.

## 3. Labels and BPM

1. **Put the BPM and Save next to the Tap button.** On a 900 px high window Save is at 1,084 px, under the player, so you tap without seeing the number.
2. **Make the track title the big text.** The release name is at 30 px and the track you must play is small and grey, yet the track is what changes each time.
3. **Keys for the whole loop:** Enter = save, right arrow = skip, H = half, D = double. Today only the space bar works.
4. **Fix the wording.** The button says "Record and compute" and the text mentions the microphone, but the next screen is tap tempo (`app.html:501-503`, also 371, 546, 553).
5. **Select all and shift-click** in Collection. With 1,475 releases without a label, ticking one by one does not work. claudiOrg already has both.
6. **Keep the print queue** after a page reload. It lives only in memory.
7. **Show the real label before printing.** The queue shows a simplified card without the BPM scale, which is the best part of the product.
8. **One top bar.** There are two (108 px), claudiOrg is in both, and "Classic pages" is still offered.

## 4. Shelves (claudiOrg)

1. **Show over-full crates.** Capacity is 60 and five crates are above it: C1.1 (69), A4.1 (68), B2.2 (67), B3.4 (67), A2.1 (63). The bars compare with the fullest crate, not with the capacity.
2. **Say what is not shelved.** 10 releases in the collection have no crate, and nothing tells you.
3. **Bring BPM, Digital and Crate into view.** In Releases they start beyond the right edge at 1440 px. Narrow Artist, Title and Style.
4. **One name per crate.** Labels shows "27C·1", claudiOrg shows "C1.1 · cube 27".
5. **Unit B looks selected.** Its teal background is the same colour as a selected row and has no meaning.
6. **Show artist and title in the open crate's table.** They are off by default, so the rows show only year, style, BPM and date.
7. **Load the font locally.** The shelves page does not load Fira Sans. Your Mac has Fira Sans Condensed installed, which hides it. The label fonts are already in `wide89/release/fonts` (Condensed only).

## 5. Website and phone

1. The hub says shelving is "Coming soon", but it works in the Mac app.
2. Names: the same thing is called Ultrasuoni, Inbox, djAdmin, trackClaudio, traClaudio and News; shelving is crateClaudio and claudiOrg. For customers, keep soundClaudio as the only brand and call the sections **Labels, News, Shelves**.
3. The public QR page works and is clean, but making a QR label still needs a Terminal command.

## 6. Install and first run

1. **No pictures.** The public README has none. A photo of a printed label on a sleeve should be the first thing on the page.
2. **Too many choices.** Two ways to install and 10 files on the release page. Offer one: the Mac app.
3. **macOS blocks the app** because it is not signed. A paid Apple developer account removes that step (99 USD a year, from DECISIONS.md, not re-checked).
4. **A privacy sentence is not true.** "Nothing leaves your computer except the calls to Discogs": the app also contacts Google Fonts, Bandcamp, YouTube, MusicBrainz, AcousticBrainz and GitHub. Correct it, and serve the fonts locally.
5. **Try before you connect.** A sample collection would let people see labels and shelves without a Discogs token.
6. The microphone is listed as a normal feature, but it was 5-16% off in your own test. Mark it experimental in the README's first list.

## 7. Features worth adding, in order

| # | Feature | Why | What is already there |
|---|---|---|---|
| 1 | **"What mixes with this?"** Pick or scan a record, get the tracks within your pitch range (and 45s played at 33), with the crate of each | Neither competitor page mentions it | 6,183 of 7,708 tracks have a BPM, and every shelved record has a crate |
| 2 | **Musical key** on labels and in filters | Label Mate prints it; soundClaudio has no key field | Your Rekordbox library is already read, and it normally holds the key (inferred) |
| 3 | **Bag list for a gig**: choose records, get a pick list in crate order, tick them off when they go back | Shelfify has it | Print queue, crate order, move and undo |
| 4 | **QR label from the normal print page**, plus a private view with crate and matches | Makes the phone useful at the shelf | The page and the label code exist |
| 5 | **Half and double BPM matching** | Fixes missed Drum n Bass and Dubstep | Filter code exists |
| 6 | **Sample collection** | Lets people try it in a minute | Synthetic test data exists |

## 8. Selling points

**Suggested headline:** *Know what mixes, and which crate it is in.* It needs feature 1. Until then: *Labels that show how far each record can be pitched.*

True today:
- Labels show the BPM and the ±8% range it can reach, and for 45s the range at 33.
- It shows which of your records you also own digitally and in what quality, and can put the missing ones in your Bandcamp cart. In your collection 990 of 1,496 releases are missing.
- It sorts your collection into your real crates by genre, and prints the labels in that order, so you file as you peel.
- Every BPM says where it came from, and a better source is never replaced by a worse one.
- The BPMs are written back to your own Discogs collection.
- Any printer works: it makes a PDF.

Do not claim: accurate microphone BPM, "nothing leaves your computer", or being the only app that prints BPM labels.

**Competition** (from their own public pages, 2026-12-24, not tested)
- **Label Mate** (iPhone, Android): scans a record, plays it, prints labels with BPM and key, price tags. Free with a paid version. It covers basic BPM labels, so that alone will not sell.
- **Shelfify** (iPhone, iPad): Discogs collection on a drawing of your shelves, search by cover photo, setlists. Free version stops at 100 records on shelves.
- soundClaudio's room: Mac and Rekordbox users with large collections, where labels, crates and digital copies work together.

## 9. What breaks first at 100x

- **Collection size:** the shelves page downloads everything at once: 1.2 MB for 1,496 releases, so about 120 MB for 150,000 (inferred). Discogs allows about one request a second.
- **Users:** support for the unsigned installer, before any server.
- **Disk:** `labClaudio/dist` is 3.1 GB of old builds inside an iCloud-synced folder.

## 10. People to ask

- **Claudio at Ultrasuoni:** show a printed label to three customers and note the first question they ask.
- **The tester with the old iMac:** record the screen of a first install.
- **A Drum n Bass or Hip Hop DJ:** 174 or 87 on the label? That decides section 2.

## Confidence

Section 1: 95%. To reach 100%: restart the service, and open the Inbox on a real iPhone.
Sections 3-6: 85%. To reach 100%: watch one person who is not Marco make their first label.
Sections 7-8: 65%. To reach 100%: ask five vinyl DJs, and try both competitor apps.
