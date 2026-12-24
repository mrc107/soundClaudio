#!/usr/bin/env python3
"""Build "soundClaudio Demo.app": the Mac app with the owner's records in it, to hand to a friend. Mail, orders and Discogs are off in it
(labClaudio/demo.py). Nothing is sent anywhere: it leaves two zip files in --out.

  /opt/homebrew/bin/python3 demo/build_demo.py                  dry run: says what would go in, writes nothing outside a temporary folder
  /opt/homebrew/bin/python3 demo/build_demo.py --apply          both apps (Apple chip and Intel)
  /opt/homebrew/bin/python3 demo/build_demo.py --apply --arch arm64
  --data   the labClaudio folder with the records (default: the one the running app uses)      --news   viewer/dist-news.json

The records are read, never changed: the database is copied first. What leaves this Mac is on the lists below and nothing else:
  in:   the collection, tracks, tempos, crates, pairings, covers, players, labels already made; the news cards as on the public site; orders with their prices
  out:  mail addresses, mail text (also the shop's words on a weekly bill), names of music files, old Discogs notes, links to mails, notes, private share links, prices the shop only gave by mail, logins, scan codes, backups, file paths
"""
import argparse
import csv
import datetime
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

HERE = Path(__file__).resolve().parent
HUB = HERE.parent
LAB = HUB / "labClaudio"
sys.path[:0] = [str(HUB / "viewer"), str(LAB), str(LAB / "installer")]
import news  # noqa: E402  the cleaning rules of the public site

APP = "soundClaudio Demo"
BUNDLE_ID = "local.soundclaudio.demo"
OUT = Path("~/Library/Caches/soundClaudio-build/demo").expanduser()        # outside iCloud: signing fails inside it
LIVE = Path("~/Documents/GitHub/soundClaudio").expanduser()
FILES = ["rpm_sides.csv", "ISO_Country_Codes.csv", "pairings.json", "shelf/shelf_plan.csv", "shelf/shelf_layout.json", "shelf/pins.json",
         "shelf/digital_cache.json", "shelf/digital_exclude.json", "shelf/bandcamp_cache.json", "arrivals/bpm_overrides.csv",
         "arrivals/collection_cache.json"]                # not bpm_field_log.csv: it holds what stood in the owner's Discogs notes before
MAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z][A-Za-z0-9.-]+")
MAIL_LINK = re.compile(rb"mail\.google\.com|message[-_]id", re.I)
NO_MAIL = "shop-%d@demo.invalid"                       # .invalid can never be a real address
LINK_KEEP = ["id", "status", "host", "kind", "genres", "personal", "priority", "decided_at", "currency"]
RELEASE_KEEP = ["status", "artist", "title", "format", "label", "catno", "genres", "price", "release_date", "priority", "promo_date",
                "order_date", "arrived_date", "price_charged", "best_price", "best_shop"]
RELEASE_LINKS = ["bandcamp", "soundcloud", "youtube", "clone", "other_links", "discogs"]
TOTAL_KEEP = ["date", "total_stated", "special_total", "sum_items", "diff_vs_tot", "n_items"]
ARRIVAL_KEEP = ["date", "price", "matched_release", "confidence"]


# of a Discogs release: no free text and no names of the members who wrote it
DISCOGS_KEEP = ["videos", "id", "title", "year", "released", "country", "genres", "styles", "formats", "labels", "artists", "artists_sort", "extraartists", "tracklist", "images", "thumb",
                "master_id", "format_quantity", "resource_url", "uri"]


class DemoError(SystemExit):
    pass


def links(v):
    """A field with one or more links, with the rules of the public site: no words, no tracking or customer keys, no private share links.
    A Discogs search keeps its question, or it would open an empty page."""
    out = []
    for w in str(v or "").split():
        u = urlsplit(w)
        ask = [(k, x) for k, x in parse_qsl(u.query) if k in ("q", "type")] if u.scheme == "https" and u.hostname == "www.discogs.com" and u.path.startswith("/search") else []
        out.append(urlunsplit(("https", u.hostname, u.path, urlencode(ask), "")) if ask and "@" not in w else news.link(w))
    return " ".join(filter(None, out))


def clean_link(r, shops):
    """One news card with the rules of the public site, or None when its link is private."""
    url = news.link(r["url"])
    if not url:
        return None
    public_price = str(r["price_src"] or "").startswith("ld ")
    out = {k: r[k] for k in LINK_KEEP}
    out.update(url=url, title=news.title(r), catno=news.text(r["catno"]), image=news.image(r["image"]), deejay_url=news.link(r["deejay_url"]),
               received=str(r["received"] or "")[:10], shop=shops.get(r["shop"], ""),
               mp3s="\n".join(filter(None, map(news.clip, str(r["mp3s"] or "").split()))),
               deejay_mp3s="\n".join(filter(None, map(news.clip, str(r["deejay_mp3s"] or "").split()))),
               price=r["price"] if public_price else "", currency=r["currency"] if public_price else "", price_src="ld demo" if public_price else "")
    return out


def clean_release(r, key):
    """One order, or None. Without an artist the title may be the subject of a mail: a promo is left out, an order keeps only its number."""
    out = {k: news.text(r[k]) for k in RELEASE_KEEP}
    if not out["artist"]:
        if r["status"] == "promo":
            return None
        out["title"] = out["catno"] or "Record"
    out["key"] = key                                       # the real key is made from the mail's subject
    out.update({k: links(r[k]) for k in RELEASE_LINKS})
    day = re.match(r"\d{4}(-\d\d-\d\d)?", str(r["expected_arrival"] or ""))
    out["expected_arrival"] = day.group(0) if day else ""
    return out


def make_db(src, dst):
    """A new database with only the allowed columns: written from scratch, so nothing removed is still hiding in the file. -> counts"""
    from tracker import store
    with tempfile.TemporaryDirectory() as td:
        copy = Path(td) / "copy.db"
        a, b = sqlite3.connect(f"file:{src}?mode=ro", uri=True), sqlite3.connect(copy)
        with b:
            a.backup(b)
        a.close()
        b.row_factory = sqlite3.Row
        rows = {t: [dict(r) for r in b.execute(f'select * from "{t}"')] for t in ("Links", "Releases", "Totali", "Arrivals")}
        saved = b.execute("select value from settings where key='SETTINGS'").fetchone()
        b.close()
    shops = json.loads(saved[0]).get("shops") or [] if saved else []
    mails = sorted({s["email"] for s in shops} | {r["shop"] for r in rows["Links"] if r["shop"]})
    alias = {m: NO_MAIL % (i + 1) for i, m in enumerate(mails)}
    store.Store(dst).set_setting("SETTINGS", json.dumps({
        "shops": [{"email": alias[s["email"]], "name": news.text(s["name"]), "order": s["order"], "cart": ""} for s in shops],
        "tasteLabels": [], "personalWord": "", "discogsUser": ""}))
    releases = {r["key"]: c for i, r in enumerate(rows["Releases"], 1) if (c := clean_release(r, f"demo-{i}"))}
    bills = {m: f"demo-bill-{i}" for i, m in enumerate(sorted({r["link"] for r in rows["Totali"] if r["link"]} | {r["totale_link"] for r in rows["Arrivals"] if r["totale_link"]}), 1)}

    def arrival(r):
        """A line of a weekly bill. The words are the shop's own from its mail, so they stay here: the page shows the record it was matched to."""
        known = releases.get(r["matched_key"])
        return {**{k: r[k] for k in ARRIVAL_KEEP}, "matched_key": known["key"] if known else "", "as_written": "" if known else "Record",
                "matched_release": " - ".join(filter(None, (known["artist"], known["title"]))) if known else "", "totale_link": bills.get(r["totale_link"], "")}
    out = {"Links": [c for c in (clean_link(r, alias) for r in rows["Links"]) if c], "Releases": list(releases.values()),
           "Totali": [{**{k: r[k] for k in TOTAL_KEEP}, "link": bills.get(r["link"], ""), "message_id": f"demo-{i}"} for i, r in enumerate(rows["Totali"])],
           "Arrivals": [arrival(r) for r in rows["Arrivals"]]}
    db = sqlite3.connect(dst)
    with db:
        for t, rs in out.items():
            for r in rs:
                db.execute(f'insert into "{t}" ({",".join(chr(34) + k + chr(34) for k in r)}) values ({",".join("?" * len(r))})', list(r.values()))
    db.execute("pragma wal_checkpoint(truncate)")
    db.execute("pragma journal_mode=delete")
    db.execute("vacuum")
    db.close()
    for side in ("-wal", "-shm"):
        Path(str(dst) + side).unlink(missing_ok=True)
    return {t: len(rs) for t, rs in out.items()} | {"left out": len(rows["Links"]) - len(out["Links"])}


def copy_data(src, dst):
    """The files on the list, the newest records file, and the covers with their players."""
    recs = [(int(m.group(1)), p) for p in Path(src).glob("records_v*.csv") if (m := re.fullmatch(r"records_v(\d+)\.csv", p.name))]
    if not recs:
        raise DemoError(f"no records_vN.csv in {src}")
    for rel in [max(recs)[1].name] + FILES:
        f = Path(src) / rel
        if f.is_file():
            (Path(dst) / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, Path(dst) / rel)
    art = Path(dst) / "arrivals" / "art_cache"
    art.mkdir(parents=True)
    for f in sorted((Path(src) / "labels_store").glob("*/*")):                 # the labels already made: "Label made" in the Collection
        if re.fullmatch(r"\d+x\d+", f.parent.name) and re.fullmatch(r"\d+\.(pdf|fp)", f.name):
            to = Path(dst) / "labels_store" / f.parent.name / f.name
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, to)
    d = Path(dst) / "shelf" / "digital_cache.json"
    if d.is_file():                                                            # quality of the digital files, without the names of the files
        j = json.loads(d.read_text(encoding="utf-8"))
        for t in (j.get("tracks") or {}).values():
            t.pop("path_hint", None)
        d.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    today = datetime.date.today().isoformat()
    (Path(dst) / "arrivals" / "state.json").write_text(json.dumps({"last_run": today, "batches": {}}), encoding="utf-8")
    n = 0
    for f in sorted((Path(src) / "arrivals" / "art_cache").iterdir()):
        if re.fullmatch(r"\d+\.(jpg|none|clips\.json)", f.name):
            shutil.copyfile(f, art / f.name)
            n += f.suffix == ".jpg"
        elif re.fullmatch(r"\d+\.json", f.name):
            d = json.loads(f.read_text(encoding="utf-8"))
            d = {k: d[k] for k in DISCOGS_KEEP if k in d}
            d["videos"] = [{k: v[k] for k in ("uri", "title", "duration") if k in v} for v in d.get("videos") or [] if not news.private(v.get("uri"))]
            (art / f.name).write_text(MAIL.sub(b"", json.dumps(d).encode()).decode(), encoding="utf-8")
    return n


def news_players(path, db):
    """link id -> the players already found for the public site, so the cards play without a Discogs login."""
    import hashlib
    try:
        cards = {c["id"]: c["sources"] for c in news.load(path)["cards"]}
    except (OSError, ValueError, KeyError, TypeError, news.NewsError):
        return {}
    con = sqlite3.connect(db)
    ids = [r[0] for r in con.execute("select id from Links")]
    con.close()
    got = {i: cards.get(hashlib.sha256(i.encode()).hexdigest()[:12]) for i in ids}
    return {i: s for i, s in got.items() if s}


def scan(folder, secrets=()):
    """[(file, what)]: anything that looks private in the finished folder. Covers and label drawings (compressed) are only checked for the secrets."""
    bad = []
    for f in sorted(p for p in Path(folder).rglob("*") if p.is_file()):
        data, name = f.read_bytes(), str(f.relative_to(folder))
        bad += [(name, "a login or address of this Mac")] if any(s.encode().lower() in data.lower() for s in secrets if s) else []
        if f.suffix in (".jpg", ".pdf"):
            continue
        bad += [(name, "a mail address")] if any(b"@demo.invalid" not in m.lower() for m in MAIL.findall(data) if not m[-4:].lower() in (b".jpg", b".png")) else []
        bad += [(name, "a link to a mail")] if MAIL_LINK.search(data.replace(b"message_id", b"")) else []
        bad += [(name, "a folder of this Mac")] if re.search(rb"/Users/|/Volumes/", data) else []
        bad += [(name, "a private share link")] if any(news.private(w.decode("utf-8", "replace")) for w in re.findall(rb"https?://[^\s\"'<>\\]+", data)) else []
    return bad


def make_seed(seed, data, db, news_file, secrets=(), stamp=None):
    """The folder that goes into the app. Raises when anything private is still in it. -> counts"""
    (Path(seed) / "data").mkdir(parents=True)
    covers = copy_data(data, Path(seed) / "data")
    counts = make_db(db, Path(seed) / "tracker.db")
    players = news_players(news_file, Path(seed) / "tracker.db")
    (Path(seed) / "data" / "news_sources.json").write_text(json.dumps(players), encoding="utf-8")
    (Path(seed) / "BUILD").write_text((stamp or datetime.datetime.now().strftime("%Y%m%d-%H%M")) + "\n", encoding="utf-8")
    bad = scan(seed, secrets)
    if bad:
        raise DemoError("Not built, this looks private:\n" + "\n".join(f"  {n}: {w}" for n, w in bad[:40]))
    return counts | {"covers": covers, "cards with a player": len(players)}


DEMO_START = '''export LABCLAUDIO_DEMO=1
export LABCLAUDIO_DEMO_SEED="$RES/demo-records"
mkdir -p "$HOME/Library/Application Support/soundClaudio Demo" || exit 1
export HOME="$HOME/Library/Application Support/soundClaudio Demo"      # settings, logs and records of the demo stay in here
unset DISCOGS_TOKEN DISCOGS_USER LABCLAUDIO_DATA LABCLAUDIO_TRACKER_DB LABCLAUDIO_PORT
export DISCOGS_USER=demo
'''


def dress(M):
    """Turn the normal app's builder into the demo's: other name, other identity, start script with the switch on."""
    line = 'export LABCLAUDIO_APP_PLIST="$CONTENTS/Info.plist"\n'
    if M.LAUNCHER.count(line) != 1:
        raise DemoError("the app's start script changed: look at DEMO_START again")
    M.APP_NAME, M.BUNDLE_ID, M.LAUNCHER = APP, BUNDLE_ID, M.LAUNCHER.replace(line, DEMO_START + line)
    M.zip_name = lambda version, arch: f"soundClaudio-Demo-{'Apple-chip' if arch == 'arm64' else 'Intel'}.zip"


def main(argv=None):
    ap = argparse.ArgumentParser(description="build the demo copy for a friend")
    ap.add_argument("--apply", action="store_true", help="build (without it: a dry run)")
    ap.add_argument("--names", action="store_true", help="also print every title of the orders and news cards: no program can spot a friend's name in one")
    ap.add_argument("--arch", action="append", choices=["arm64", "x86_64"])
    ap.add_argument("--data", type=Path, default=LIVE / "labClaudio")
    ap.add_argument("--db", type=Path, default=Path("~/Library/Application Support/soundClaudio/tracker/tracker.db").expanduser())
    ap.add_argument("--news", type=Path, default=LIVE / "viewer" / "dist-news.json")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    import build_mac_app as M
    import build_package as BP
    import export_public as X
    secrets = set(BP.secrets_to_look_for()) | set(X.local_secrets())
    with tempfile.TemporaryDirectory() as td:
        seed = Path(td) / "demo-records"
        counts = make_seed(seed, a.data, a.db, a.news, secrets)
        size = sum(f.stat().st_size for f in seed.rglob("*") if f.is_file()) / 1e6
        print(f"clean copy: {size:.0f} MB, " + ", ".join(f"{k} {v}" for k, v in counts.items()))
        if a.names:
            con = sqlite3.connect(seed / "tracker.db")
            print("\n".join(["ORDERS"] + [f"  {x} - {t}" for x, t in con.execute("select artist, title from Releases")] + ["NEWS"] + [f"  {t}" for t, in con.execute("select title from Links")]))
            con.close()
        if not a.apply:
            print("dry run: nothing was built. Add --apply")
            return 0
        dress(M)
        M.build(a.arch, a.out, extra=lambda res: shutil.copytree(seed, res / "demo-records"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
