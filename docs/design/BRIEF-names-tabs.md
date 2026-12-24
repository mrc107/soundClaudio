# Brief: new names and five tabs (plan B2, B3; app part of B4)
Source of truth: ../../UX-REVIEW.md sections 2, 3, 4 and 6 step 2. "Names and one navigation row; no page moves yet."

## Rules
- Only what users READ changes. Never rename addresses, code or file names, CSS classes, data values, settings keys, /ping, bundle id, LaunchAgent, folders (~/labClaudio), `source` values such as "checked" (translate them only when shown), or the shelf plan's section value "New arrivals" (show it as "To file").
- soundClaudio is the only brand. No labClaudio, traClaudio, claudiOrg, djAdmin in visible text (except real file, folder and download names).
- No emoji. Icons are 24x24 line icons, stroke currentColor 1.8, round caps, aria-hidden, always beside a word.
- Old addresses keep working.

## Tabs (one row, same on every page, shell.js)
| Tab | Address | Notes |
|---|---|---|
| Collection | /collection | also `/`: the start page |
| Print | /print | new address, serves app.html |
| Shelves | /shelves, /shelves/setup | |
| Shops | /tracker, /ui/tracker/* | |
| Settings | /setup | tracker settings stay under Shops for now |

## Names
Labels, labClaudio -> Print | claudiOrg -> Shelves | traClaudio -> Shops | News, Inbox -> New releases | Arrivals -> Deliveries | Weekly totals, totale, nuovo totale -> Shop bills (keep "nuovo totale" once, in the help text, as the mail's name) | New arrivals (paste) -> Add records | New arrivals (crate) -> To file | Bin -> Skipped | Done -> Ordered | Tip -> Picked for you | Label on file -> Label made | No label yet -> Not made | column and field "Label" meaning the record company -> Record label | unit -> shelf, cube and crate and section-as-a-place -> crate; drop the second number ("cube 27") | Record and compute -> Add BPMs | Re-scan, Scan (microphone) -> Listen (experimental) | source "checked" -> Confirmed by you | Draft (player button) -> Order writes a draft | Classic pages -> link removed.
Keep the words "Discogs token" and "app password".
