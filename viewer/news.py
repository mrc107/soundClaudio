#!/usr/bin/env python3
"""Collect the news for the shared New releases page: viewer/dist-news.json (git-ignored), from a COPY of the tracker's database.

Run with labClaudio's own Python (it uses labClaudio's code to find the previews); dry run by default:
  ~/Library/"Application Support"/soundClaudio/labClaudio/venvs/arrivals/bin/python viewer/news.py --apply
Safe to stop and run again: previews already found are kept. Then viewer/export.py puts the file online with the rest.

Only the keys in CARD_KEYS leave the Mac. Never: mail text, subject, mail link, notes, choices (order, wishlist, skip), shop account, bills.
"""
import argparse, datetime, hashlib, json, os, re, sqlite3, sys, tempfile, time
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit

HERE = Path(__file__).resolve().parent
OUT = HERE / "dist-news.json"
MAXTEXT = 300
CARD_KEYS = ["id", "url", "host", "kind", "title", "catno", "genres", "tip", "first", "image", "deejay_url", "received", "price", "currency", "sources"]
SOURCE_KEYS = {"src", "embed", "tracks", "probe", "guess", "matched", "discogs"}
TRACK_KEYS = {"title", "mp3", "dur"}
KINDS = {"store", "bandcamp", "soundcloud", "youtube", "deejay"}
LINK_QUERY = {"v", "list", "id", "p"}                 # which record a page shows; anything else (tracking, private tokens) is cut
CLIP_QUERY = {"dl", "v", "version"}                   # a clip whose address holds any other key (Dropbox share keys) is left out
EMBEDS = {"bandcamp.com", "www.youtube.com", "www.youtube-nocookie.com", "w.soundcloud.com"}       # the same list as worker/viewer.mjs


class NewsError(Exception):
    pass


# Share links that are a key in themselves: whoever has the address can listen. SoundCloud and Samply put it in the path, Dropbox too.
PRIVATE = re.compile(r"soundcloud\.com/\S*/s-[a-z0-9]+|secret_token|//([\w-]+\.)*(samply\.app|dropbox\.com|dropboxusercontent\.com|we\.tl|wetransfer\.com|drive\.google\.com)(?=[/:?]|$)", re.I)


def private(v):
    v = str(v or "")
    for _ in range(3):                                # an embedded player holds the address encoded, sometimes twice
        if PRIVATE.search(v):
            return True
        v = unquote(v)
    return False


def text(v):
    return re.sub(r"\S+@\S+\.\S+", "", "" if v is None else str(v)).strip()[:MAXTEXT]


def https(v):
    try:
        u = urlsplit(str(v or "").strip())
        return u if u.scheme == "https" and u.hostname and not u.username and "@" not in str(v) else None
    except ValueError:
        return None


def link(v):
    """A shop link without tracking or private tokens, or ''. A private share link gives '' (the whole card is then left out)."""
    u = None if private(v) else https(v)
    return urlunsplit((u.scheme, u.netloc, u.path, urlencode([(k, x) for k, x in parse_qsl(u.query) if k in LINK_QUERY]), "")) if u else ""


def clip(v):
    v = str(v or "").strip().rstrip("\\")
    u = https(v)
    return v if u and not private(v) and all(k in CLIP_QUERY for k, _ in parse_qsl(u.query, keep_blank_values=True)) else ""


def image(v):
    u = https(v)
    return v if u and len(v) <= 1000 and not private(v) else ""


def slug_name(url):
    """'…/Overt_Byeffect_EP_MCRV020_Vinyl__1252093/lang_it' -> 'Overt Byeffect EP MCRV020': a name when the mail only gave a loose phrase."""
    best = ""
    for part in unquote(urlsplit(url).path).split("*")[0].split("/"):
        part = re.sub(r"_Vinyl__\d+.*$|-vinyl$", "", part, flags=re.I)
        words = re.sub(r"^\d+-", "", part)
        words = re.sub(r"[-_\s]+", " ", words).strip()
        if len(re.findall(r"[^\W\d]", words)) >= 3 and not re.match(r"(lang|products?|releases?|master|records)\b", words, re.I) and len(words) > len(best):
            best = words
    return best.title() if best.islower() else best


def title(row):
    """The record's name. When it is only a phrase from the mail, use the name in the shop's address instead."""
    t, ctx = text(row["title"]), text(row["context"])
    player = {"soundcloud": "SoundCloud track", "youtube": "YouTube video"}.get(row["kind"])
    if t and (t != ctx or (player and re.search(r"\s[-\u2013\u2014]\s", t))):        # "Artist - Title" is a name, a loose phrase is not
        return t
    if player:
        return player
    return text(slug_name(row["url"])) or text(row["host"]) or "Record"


def source(s):
    """One player: an embedded one from a known site, or a list of clips. None when nothing may be shared."""
    out = {"src": text(s.get("src"))}
    if s.get("embed"):
        u = https(s["embed"])
        if not u or u.hostname not in EMBEDS or private(s["embed"]):
            return None
        out["embed"] = s["embed"]
    else:
        out["tracks"] = []
        for t in s.get("tracks") or []:
            if clip(t.get("mp3")):
                d = t.get("dur")
                out["tracks"].append({"title": text(t.get("title")), "mp3": clip(t["mp3"]), "dur": round(d) if isinstance(d, (int, float)) else 0})
        if not out["tracks"]:
            return None
        if s.get("probe"):
            out["probe"] = True
    if s.get("guess"):
        out.update(guess=True, matched=text(s.get("matched")), discogs=link(s.get("discogs")))
    return out


def card(row, sources):
    day = re.match(r"\d{4}-\d\d-\d\d", str(row["received"] or ""))
    public_price = str(row["price_src"] or "").startswith("ld ")            # read from the shop's public page, not from a mail
    return {"id": hashlib.sha256(str(row["id"]).encode()).hexdigest()[:12], "url": link(row["url"]), "host": text(row["host"]),
            "kind": row["kind"] if row["kind"] in KINDS else "store", "title": title(row), "catno": text(row["catno"]), "genres": text(row["genres"]),
            "tip": row["personal"] == "yes", "first": row["priority"] == "yes", "image": image(row["image"]), "deejay_url": link(row["deejay_url"]),
            "received": day.group(0) if day else "", "price": text(row["price"]) if public_price else "",
            "currency": text(row["currency"]) if public_price else "", "sources": [x for x in map(source, sources) if x]}


def validate(data):
    """Raise unless data is exactly the shared shape. export.py calls this again before anything goes online."""
    if not isinstance(data, dict) or set(data) != {"version", "generated", "cards"} or data["version"] != 1 or not isinstance(data["cards"], list):
        raise NewsError("news: not the expected file")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(data["generated"])):
        raise NewsError("news: no date")
    ids = set()
    for n, c in enumerate(data["cards"]):
        def bad(why): raise NewsError("news card %d: %s" % (n, why))
        if not isinstance(c, dict) or set(c) != set(CARD_KEYS): bad("keys are not the agreed ones")
        for k in CARD_KEYS:
            want = bool if k in ("tip", "first") else list if k == "sources" else str
            if type(c[k]) is not want: bad(k + " has the wrong type")
        if not re.fullmatch(r"[0-9a-f]{12}", c["id"]) or c["id"] in ids: bad("id")
        ids.add(c["id"])
        if not c["url"] or c["url"] != link(c["url"]) or c["deejay_url"] != link(c["deejay_url"]) or c["image"] != image(c["image"]): bad("a link is not clean")
        if c["received"] and not re.fullmatch(r"\d{4}-\d\d-\d\d", c["received"]): bad("date")
        if any(c[k] != text(c[k]) for k in ("host", "title", "catno", "genres", "price", "currency")): bad("a text is too long or holds an address")
        for s in c["sources"]:
            if not isinstance(s, dict) or not set(s) <= SOURCE_KEYS or source(s) != s: bad("a player is not clean")
            if any(set(t) != TRACK_KEYS for t in s.get("tracks", [])): bad("a clip is not clean")


def load(path=OUT):
    if path.is_symlink() or not path.is_file():
        raise NewsError("%s is missing. Make it first with viewer/news.py --apply (see the top of that file)." % path.name)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        raise NewsError("%s is not readable. Run viewer/news.py --apply again." % path.name)
    validate(data)
    return data


def save(path, obj):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, path)


def copy_db(src, dst):
    """A consistent copy, read-only on the original: the tracker's database itself is never opened by the preview code."""
    a = sqlite3.connect("file:%s?mode=ro" % src, uri=True)
    b = sqlite3.connect(dst)
    with b:
        a.backup(b)
    a.close(); b.close()


class Finder:
    """api_sources(), plus: did a lookup fail on the way? Then the (empty) answer is not kept and the next run asks again."""
    def __init__(self, db):
        lab = HERE.parent / "labClaudio"
        sys.path[:0] = [str(lab / "arrivals"), str(lab)]
        import labels_server as L
        from tracker import api as A
        from tracker.store import Store
        self.failed = False
        self.api = A.Api(Store(db))
        self.api.discogs, self.api.clips, self.api.fetch = self.watch(L.tracker_discogs), self.watch(L.clips_for), self.watch(self.api.fetch)
        self.api.bandcamp_player = self.watch(L.bandcamp_page_player)             # raises when Bandcamp did not answer

    def watch(self, fn):
        def call(*a, **kw):
            try:
                out = fn(*a, **kw)
                if isinstance(out, dict) and out.get("sure") is False:        # Bandcamp did not answer
                    self.failed = True
                return out
            except BaseException:
                self.failed = True
                raise
        return call

    def __call__(self, id):
        self.failed = False
        return self.api.api_sources(id), not self.failed


def cache_key(r):
    """Name of a card's saved answer. Bandcamp cards have their own mark: answers saved before the page player existed said "nothing" for all of them."""
    host = (urlsplit(str(r["url"] or "")).hostname or "").lower()
    mark = ["page player 1"] if host == "bandcamp.com" or host.endswith(".bandcamp.com") else []
    return hashlib.sha256("\n".join([str(r[k] or "") for k in ("id", "url", "title", "mp3s", "deejay_mp3s")] + mark).encode()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--apply", action="store_true", help="look for previews and write the file (default: only count)")
    ap.add_argument("--limit", type=int, default=2000, help="look up at most this many cards")
    a = ap.parse_args(argv)
    os.umask(0o077)
    with tempfile.TemporaryDirectory() as t:
        sys.path.insert(0, str(HERE.parent / "labClaudio"))
        from tracker.store import default_db_path
        db = str(Path(t) / "tracker.db")
        copy_db(os.environ.get("LABCLAUDIO_TRACKER_DB") or default_db_path(), db)
        con = sqlite3.connect(db); con.row_factory = sqlite3.Row
        rows = [r for r in con.execute("select * from Links where status in ('open','wishlist') order by received desc") if link(r["url"])]
        con.close()
        cache_file = HERE / "dist-news.cache.json"
        cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.is_file() else {}
        key = cache_key
        todo = [r for r in rows if key(r) not in cache][:a.limit]
        print("News cards: %d | previews still to look up: %d" % (len(rows), len(todo)), flush=True)
        if not a.apply:
            print("Dry run: nothing written. Fields per card: " + ", ".join(CARD_KEYS)); return 0
        find, failed, t0, unsure = Finder(db), 0, time.time(), {}
        for n, r in enumerate(todo, 1):
            try:
                got, sure = find(r["id"])
            except Exception as e:  # noqa: BLE001  one card must not stop the rest
                got, sure = [], False
                print("  not looked up (%s)" % type(e).__name__, flush=True)
            if sure:
                cache[key(r)] = got
            else:                                       # used today, looked up again next time
                unsure[key(r)] = got; failed += 1
            if n % 20 == 0 or n == len(todo):
                save(cache_file, cache)
                print("%d/%d, %.0f s, %d to try again" % (n, len(todo), time.time() - t0, failed), flush=True)
        data = {"version": 1, "generated": datetime.date.today().isoformat(), "cards": [card(r, cache.get(key(r)) or unsure.get(key(r), [])) for r in rows]}
        validate(data)
        save(OUT, data)
        print("Written %s: %d cards, %d with a player" % (OUT.name, len(rows), sum(1 for c in data["cards"] if c["sources"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
