#!/usr/bin/env python3
"""Build viewer/dist/ (the read-only collection site) from the running labClaudio.

Dry run by default. --write builds a fresh folder and swaps it in. Standard library only.
"""
import argparse, datetime, importlib.util, json, os, re, shutil, sys, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import news, page

HERE = Path(__file__).resolve().parent
DATA_REL = Path("data/collection.json")
MAXTEXT = 300
ID_RE = re.compile(r"[0-9]+\Z")
VIDEO_RE = re.compile(r"[A-Za-z0-9_-]{11}\Z")
ALBUM_RE = re.compile(r"album=([0-9]+)")

CUBE_KEYS = {"code": str, "unit": str, "col": int, "row": int, "sections": list}
REC_KEYS = ["id", "artist", "title", "label", "catno", "year", "country", "styles", "genres", "cube", "section", "added",
            "place", "cover",
            "rpm", "bandcamp", "bc_tracks", "videos", "tracks"]
VIDEO_KEYS = ["id", "title"]
BC_TRACK_KEYS = ["id", "title"]
TRACK_KEYS = ["pos", "title", "artist", "bpm"]
TOP_KEYS = ["version", "generated", "cubes", "records"]


class ExportError(Exception):
    pass


# ---------- build ----------

def text(v):
    if isinstance(v, bool) or not (v is None or isinstance(v, (str, int, float))):
        raise ExportError("A text field holds a %s; labClaudio's data changed shape. Nothing exported." % type(v).__name__)
    return ("" if v is None else str(v)).strip()[:MAXTEXT]


def to_int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def bpm_value(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if not 20 <= f <= 400:
        return None
    return int(f) if f == int(f) else round(f, 1)


def year_text(v):
    n = to_int(v, 0)
    return str(n) if n > 0 else ""


def players(clips):
    """(bandcamp digits or '', [video dicts]) from a raw .clips.json dict."""
    if not isinstance(clips, dict):
        return "", []
    m = ALBUM_RE.search(str(clips.get("bandcamp") or ""))
    videos = []
    for v in clips.get("videos") or []:
        if isinstance(v, dict) and VIDEO_RE.match(str(v.get("id") or "")):
            videos.append({"id": str(v["id"]), "title": text(v.get("title"))})
    return (m.group(1) if m else ""), videos


def bandcamp_tracks(clips, bandcamp):
    """Bandcamp's ids and titles of the album's tracks, so that the site's player can open on one; none without the album."""
    found = clips.get("bc_tracks") if bandcamp else None
    return [{"id": str(t["id"]), "title": text(t.get("title"))} for t in found or []
            if isinstance(t, dict) and ID_RE.match(str(t.get("id") or ""))]


def build_track(t):
    return {"pos": text(t.get("pos")), "title": text(t.get("track")), "artist": text(t.get("artist")),
            "bpm": bpm_value(t.get("bpm"))}


def day(v):
    """The date a record was added, as 2026-12-24, or empty. Anything else is left out."""
    return v if isinstance(v, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", v, re.ASCII) else ""


def split_list(v):
    if isinstance(v, list):
        return [text(s) for s in v if text(s).strip()]
    return [s.strip() for s in text(v).split(";") if s.strip()]


def build_record(src, cube, place, clips, has_cover):
    bandcamp, videos = players(clips)
    return {
        "id": text(src.get("id")),
        "artist": text(src.get("artist")),
        "title": text(src.get("release")),
        "label": text(src.get("label")),
        "catno": text(src.get("catno")),
        "year": year_text(src.get("year")),
        "country": text(src.get("country")),
        "styles": split_list(src.get("styles")),
        "genres": split_list(src.get("genres")),
        "cube": cube,
        "section": text(src.get("section")),
        "added": day(src.get("added")),
        "place": place,
        "cover": bool(has_cover),
        "rpm": text(src.get("rpm")),
        "bandcamp": bandcamp,
        "bc_tracks": bandcamp_tracks(clips, bandcamp),
        "videos": videos,
        "tracks": [build_track(t) for t in src.get("tracks") or [] if isinstance(t, dict)],
    }


def owned_items(collection):
    """Collection items with a digits id, first occurrence only."""
    seen, out = set(), []
    for it in collection.get("items") or []:
        i = str(it.get("id", ""))
        if ID_RE.match(i) and i not in seen:
            seen.add(i)
            out.append(it)
    return out


def skipped_ids(shelves, collection):
    """Shelf records that the collection does not list: they are not exported."""
    owned = {str(i["id"]) for i in owned_items(collection)}
    return [i for i in shelves.get("releases") or {} if i not in owned]


def build(shelves, collection, clips_by_id, cover_ids, today):
    """The whole collection: first the records on a shelf, in shelf order (Shelves page), then the ones without a crate, with crate "" and place 0."""
    owned = owned_items(collection)
    owned_ids = {str(i["id"]) for i in owned}
    releases = shelves.get("releases") or {}
    done, records, cubes = set(), [], []
    for c in shelves.get("cubes") or []:
        code = text(c.get("code"))
        cubes.append({"code": code, "unit": text(c.get("unit")), "col": to_int(c.get("col")),
                      "row": to_int(c.get("row")),
                      "sections": [text(s.get("name")) for s in c.get("sections") or [] if isinstance(s, dict)]})
        place = 0
        for i in c.get("ids") or []:
            i = str(i)
            if i in owned_ids and i in releases and i not in done:
                place += 1
                done.add(i)
                records.append(build_record(releases[i], code, place, clips_by_id.get(i), i in cover_ids))
    for it in owned:
        i = str(it["id"])
        if i not in done:
            src = releases.get(i) if isinstance(releases.get(i), dict) else {**it, "release": it.get("title"), "tracks": []}       # the app knows the tracks of a record without a crate too
            records.append(build_record(src, "", 0, clips_by_id.get(i), i in cover_ids))
    return {"version": 1, "generated": today, "cubes": cubes, "records": records}


# ---------- validate ----------

def _fail(path, msg):
    raise ExportError("%s: %s" % (path, msg))


def _keys(obj, expected, path):
    if not isinstance(obj, dict):
        _fail(path, "not an object")
    extra, missing = set(obj) - set(expected), set(expected) - set(obj)
    if extra:
        _fail(path, "key not in the contract: %s" % sorted(extra))
    if missing:
        _fail(path, "missing key: %s" % sorted(missing))


def _str(v, path):
    if not isinstance(v, str):
        _fail(path, "not text")
    if len(v) > MAXTEXT:
        _fail(path, "text over %d characters" % MAXTEXT)


def _int(v, path):
    if isinstance(v, bool) or not isinstance(v, int):
        _fail(path, "not an integer")


def _list(v, path):
    if not isinstance(v, list):
        _fail(path, "not a list")
    return v


def validate(data):
    _keys(data, TOP_KEYS, "top")
    if data["version"] != 1 or isinstance(data["version"], bool):
        _fail("version", "must be 1")
    _str(data["generated"], "generated")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", data["generated"]):
        _fail("generated", "not a date")
    for n, c in enumerate(_list(data["cubes"], "cubes")):
        p = "cubes[%d]" % n
        _keys(c, CUBE_KEYS, p)
        for k, t in CUBE_KEYS.items():
            if t is str:
                _str(c[k], p + "." + k)
            elif t is int:
                _int(c[k], p + "." + k)
        for s in _list(c["sections"], p + ".sections"):
            _str(s, p + ".sections")
    for n, r in enumerate(_list(data["records"], "records")):
        p = "records[%d]" % n
        _keys(r, REC_KEYS, p)
        for k in ("id", "artist", "title", "label", "catno", "year", "country", "cube", "section", "rpm", "bandcamp"):
            _str(r[k], p + "." + k)
        if not ID_RE.match(r["id"]):
            _fail(p + ".id", "not digits")
        if not isinstance(r["added"], str) or r["added"] != day(r["added"]):
            _fail(p + ".added", "not a date")
        if r["bandcamp"] and not ID_RE.match(r["bandcamp"]):
            _fail(p + ".bandcamp", "not digits")
        _int(r["place"], p + ".place")
        if not isinstance(r["cover"], bool):
            _fail(p + ".cover", "not true/false")
        for k in ("styles", "genres"):
            for s in _list(r[k], p + "." + k):
                _str(s, p + "." + k)
        for t in _list(r["bc_tracks"], p + ".bc_tracks"):
            _keys(t, BC_TRACK_KEYS, p + ".bc_tracks")
            _str(t["id"], p + ".bc_tracks.id")
            _str(t["title"], p + ".bc_tracks.title")
            if not ID_RE.match(t["id"]):
                _fail(p + ".bc_tracks.id", "not digits")
        for v in _list(r["videos"], p + ".videos"):
            _keys(v, VIDEO_KEYS, p + ".videos")
            _str(v["id"], p + ".videos.id")
            _str(v["title"], p + ".videos.title")
            if not VIDEO_RE.match(v["id"]):
                _fail(p + ".videos.id", "not a 11-character video id")
        for t in _list(r["tracks"], p + ".tracks"):
            _keys(t, TRACK_KEYS, p + ".tracks")
            for k in ("pos", "title", "artist"):
                _str(t[k], p + ".tracks." + k)
            b = t["bpm"]
            if b is not None and (isinstance(b, bool) or not isinstance(b, (int, float)) or not 20 <= b <= 400):
                _fail(p + ".tracks.bpm", "outside 20..400")


# ---------- sources ----------

def check_url(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme not in ("http", "https") or u.hostname not in ("127.0.0.1", "localhost") or u.username:
        raise SystemExit("Refusing --url %r: only 127.0.0.1 or localhost is allowed." % url)


def fetch_json(url, timeout=120):
    with urllib.request.urlopen(url, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def load_sources(url):
    return fetch_json(url + "/shelves/data"), fetch_json(url + "/api/collection/all")


def check_sources(shelves, collection):
    if shelves.get("needs_setup"):
        raise ExportError("labClaudio says the shelves need setup (needs_setup is true). Nothing exported.")
    if collection.get("state") != "ready":
        raise ExportError("The collection is not ready (state=%r). Try again later." % collection.get("state"))
    if not shelves.get("releases") or not shelves.get("cubes"):
        raise ExportError("The shelves data is empty. Nothing exported.")
    if not collection.get("items"):
        raise ExportError("The collection is empty. Nothing exported.")


def read_cache(art, ids):
    """(clips_by_id, cover_ids) from labClaudio's art cache; missing files are normal, a missing folder is not."""
    if not art.is_dir():
        raise ExportError("The cover folder %s is missing. Nothing exported." % art)
    clips, covers = {}, set()
    for i in ids:
        f = art / (i + ".clips.json")
        if f.is_file() and not f.is_symlink():
            try:
                clips[i] = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                pass
        j = art / (i + ".jpg")
        if j.is_file() and not j.is_symlink() and j.stat().st_size:
            covers.add(i)
    return clips, covers


def default_art_cache(lab=None):
    """labClaudio's cover folder, where its data setting says (LABCLAUDIO_DATA, then [paths] data), else in the program folder."""
    lab = Path(lab) if lab else HERE.parent / "labClaudio"
    root, config = lab, lab / "labclaudio_config.py"
    if config.is_file():
        spec = importlib.util.spec_from_file_location("labclaudio_config_for_viewer", config)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        root = module.data_root()
    return root / "arrivals" / "art_cache"


# ---------- dist folder ----------

def is_ours(folder):
    """A folder this script made: it holds data/collection.json with version 1."""
    try:
        return json.loads((folder / DATA_REL).read_text(encoding="utf-8")).get("version") == 1
    except (OSError, ValueError, AttributeError):
        return False


def load_existing(out):
    try:
        return json.loads((out / DATA_REL).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def check_out(out):
    if out.is_symlink():
        raise ExportError("%s is a symlink; refusing." % out)
    if out.exists() and not (out.is_dir() and (not any(out.iterdir()) or is_ours(out))):
        raise ExportError("%s exists and is not a folder made by this script (and not empty); refusing." % out)


def diff(old, new):
    o = {r["id"]: r for r in (old or {}).get("records", [])}
    n = {r["id"]: r for r in new["records"]}
    added = [n[i] for i in n if i not in o]
    removed = [o[i] for i in o if i not in n]
    changed = [n[i] for i in n if i in o and o[i] != n[i]]
    return added, removed, changed


def totals(data):
    recs = data.get("records", [])
    return {"records": len(recs), "tracks": sum(len(r["tracks"]) for r in recs),
            "covers": sum(1 for r in recs if r["cover"]), "with a player": sum(1 for r in recs if r["bandcamp"] or r["videos"])}


def check_shrink(old, new):
    a, b = totals(old), totals(new)
    low = ["%s: %d, was %d" % (k, b[k], a[k]) for k in a if b[k] < a[k] * 0.9]
    if low:
        raise ExportError("More than 10%% lower than the existing copy (%s). Use --allow-shrink if that is right." % "; ".join(low))


def write_dist(data, cards, ui, art, out):
    out_new = out.with_name("%s.new.%d" % (out.name, os.getpid()))
    previous = out.with_name(out.name + ".previous")
    if previous.exists() and not (previous.is_dir() and is_ours(previous) and not previous.is_symlink()):
        raise ExportError("%s exists and is not a previous dist made by this script; refusing." % previous)
    try:
        page.build(ui, page.HERE / "site", out_new)
        (out_new / "data").mkdir(exist_ok=True)
        (out_new / "covers").mkdir(exist_ok=True)
        for r in data["records"]:
            if r["cover"]:
                src = art / (r["id"] + ".jpg")
                if src.is_symlink():
                    raise ExportError("Symlink cover: %s; refusing." % src)
                shutil.copyfile(src, out_new / "covers" / (r["id"] + ".jpg"))
        body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        (out_new / DATA_REL).write_text(body, encoding="utf-8")
        (out_new / "data/news.json").write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        # swap: old dist -> side folder, new -> dist, then the side folder becomes the previous
        side = out.with_name("%s.side.%d" % (out.name, os.getpid()))
        if out.exists() and not any(out.iterdir()):
            out.rmdir()  # an empty folder is not worth keeping as the previous copy
        if out.exists():
            os.rename(out, side)
        try:
            os.rename(out_new, out)
        except OSError:
            if side.exists():
                os.rename(side, out)
            raise
    except BaseException:
        shutil.rmtree(out_new, ignore_errors=True)
        raise
    if side.exists():  # the new copy is in place; now keep the old one as "previous"
        older = out.with_name("%s.older.%d" % (out.name, os.getpid()))
        try:
            if previous.exists():
                os.rename(previous, older)
            os.rename(side, previous)
        except OSError as e:
            raise ExportError("The new copy IS in place, but the old one could not be renamed (%s). Look for %s and %s." % (e, side, older))
        shutil.rmtree(older, ignore_errors=True)


# ---------- CLI ----------

def lines(recs):
    return ["    %s - %s" % (r["artist"], r["title"]) for r in recs[:10]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true", help="build and swap in dist (default: dry run)")
    ap.add_argument("--allow-shrink", action="store_true", help="allow totals more than 10%% lower")
    ap.add_argument("--url", default="http://127.0.0.1:8766")
    ap.add_argument("--art-cache", help="default: the one in labClaudio's data folder")
    ap.add_argument("--ui", default=str(page.UI), help="labClaudio's page files")
    ap.add_argument("--news", default=str(news.OUT), help="the file made by news.py")
    ap.add_argument("--out", default=str(HERE / "dist"))
    a = ap.parse_args(argv)
    check_url(a.url)
    out, art, ui = Path(a.out), Path(a.art_cache or default_art_cache()), Path(a.ui)
    print("Covers and players from: %s" % art)
    try:
        shelves, collection = load_sources(a.url)
        check_sources(shelves, collection)
        ids = [str(i["id"]) for i in owned_items(collection)]
        clips, covers = read_cache(art, ids)
        data = build(shelves, collection, clips, covers, datetime.date.today().isoformat())
        validate(data)
        cards = news.load(Path(a.news))
        check_out(out)
        old = load_existing(out)
        added, removed, changed = diff(old, data)
        recs = data["records"]
        with_bc = sum(1 for r in recs if r["bandcamp"])
        only_v = sum(1 for r in recs if not r["bandcamp"] and r["videos"])
        none = sum(1 for r in recs if not r["bandcamp"] and not r["videos"])
        size = len(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        skipped = skipped_ids(shelves, collection)
        print("Records exported: %d" % len(recs))
        print("Without a crate (only on the Collection page): %d" % sum(1 for r in recs if not r["cube"]))
        print("News cards: %d, collected on %s | with a player: %d" % (len(cards["cards"]), cards["generated"], sum(1 for c in cards["cards"] if c["sources"])))
        print("Skipped (on a shelf but not in the collection): %d" % len(skipped))
        print("With cover: %d | with bandcamp: %d | only videos: %d | no player: %d" % (
            sum(1 for r in recs if r["cover"]), with_bc, only_v, none))
        print("Fields exported per record: " + ", ".join(REC_KEYS))
        print("  per track: " + ", ".join(TRACK_KEYS) + " | per video: " + ", ".join(VIDEO_KEYS) + " | per Bandcamp track: " + ", ".join(BC_TRACK_KEYS))
        print("  per cube: " + ", ".join(CUBE_KEYS))
        print("collection.json size: %d bytes" % size)
        if old is None:
            print("No existing dist to compare with.")
        else:
            for name, group in (("Added", added), ("Removed", removed), ("Changed", changed)):
                print("%s: %d" % (name, len(group)))
                if group:
                    print("\n".join(lines(group)))
        if old is not None and not a.allow_shrink:
            check_shrink(old, data)
        if not a.write:
            print("Dry run: nothing written. Use --write to build %s." % out)
            return 0
        write_dist(data, cards, ui, art, out)
        print("Written: %s (previous kept as %s.previous)" % (out, out.name))
        return 0
    except (ExportError, page.PageError, news.NewsError) as e:
        print("STOPPED: %s" % e, file=sys.stderr)
        return 1
    except OSError as e:
        print("STOPPED: cannot reach labClaudio or write files: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
