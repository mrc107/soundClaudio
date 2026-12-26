#!/usr/bin/env python3
"""Fill missing player links and covers through labClaudio, slowly, one record at a time.

Dry run by default. --apply --limit N does real requests (labClaudio makes the outside calls).
"""
import argparse, json, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export

TIMEOUT = 180
MAX_FAILS = 5
MAX_SOFT = 8    # answers that look fine but saved nothing: a site may be refusing us
check_url = export.check_url


def missing(ids, art):
    """{id: (needs_clips, needs_cover)}; .jpg or .none counts as a known cover."""
    out = {}
    for i in ids:
        nc = not (art / (i + ".clips.json")).exists()
        ncv = not ((art / (i + ".jpg")).exists() or (art / (i + ".none")).exists())
        if nc or ncv:
            out[i] = (nc, ncv)
    return out


def http_get(url, timeout):
    """(status, parsed json or {})."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            body = r.read()
            status = r.status
    except urllib.error.HTTPError as e:
        return e.code, {}
    try:
        return status, json.loads(body.decode("utf-8")) if body[:1] == b"{" else {}
    except ValueError:
        return status, {}


def classify(art, i):
    try:
        d = json.loads((art / (i + ".clips.json")).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    bc, videos = export.players(d)
    return "bandcamp" if bc else "videos" if videos else "no_player"


def apply(todo, art, url, limit, pause, sleep=time.sleep):
    s = dict.fromkeys(["done", "bandcamp", "videos", "no_player", "covers", "no_cover",
                       "failures", "incomplete", "interrupted", "stopped"], 0)
    fails = soft = 0
    try:
        for n, (i, (nc, ncv)) in enumerate(todo.items()):
            if n >= limit:
                break
            if n:
                sleep(pause)
            failed = unsure = False
            if nc:
                try:
                    st, d = http_get("%s/shelves/clips?id=%s" % (url, i), TIMEOUT)
                except OSError:
                    st, d = 0, {}
                if st >= 400 or st == 0 or (isinstance(d, dict) and "error" in d):
                    failed = True
                else:
                    kind = classify(art, i)
                    if kind:
                        s[kind] += 1
                    else:
                        s["incomplete"] += 1  # answered 200 but no file: retry next time
                        unsure = True
            if ncv and not failed:
                try:
                    st, d = http_get("%s/shelves/art?id=%s" % (url, i), TIMEOUT)
                except OSError:
                    st, d = 0, {}
                if st == 404:
                    if (art / (i + ".none")).exists():
                        s["no_cover"] += 1
                    else:                     # labClaudio also says 404 when the download failed
                        s["incomplete"] += 1
                        unsure = True
                elif st >= 400 or st == 0 or (isinstance(d, dict) and "error" in d):
                    failed = True
                elif (art / (i + ".jpg")).exists():
                    s["covers"] += 1
            s["done"] += 1
            if failed:
                s["failures"] += 1
                fails += 1
                print("  failed: %s (%d in a row)" % (i, fails))
                if fails >= MAX_FAILS:
                    s["stopped"] = 1
                    print("Stopping: %d failures in a row." % MAX_FAILS)
                    break
            else:
                fails = 0
                soft = soft + 1 if unsure else 0
                if soft >= MAX_SOFT:
                    s["stopped"] = 1
                    print("Stopping: %d answers in a row saved nothing. A site may be refusing requests; try again later." % MAX_SOFT)
                    break
    except KeyboardInterrupt:
        s["interrupted"] = 1
    return s


def report(s):
    print("Done: %d | bandcamp: %d | videos only: %d | no player: %d | covers: %d | no cover: %d | "
          "incomplete (retry): %d | failures: %d%s" % (
              s["done"], s["bandcamp"], s["videos"], s["no_player"], s["covers"], s["no_cover"],
              s["incomplete"], s["failures"], " | interrupted" if s["interrupted"] else ""))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--pause", type=float, default=3.0)
    ap.add_argument("--url", default="http://127.0.0.1:8766")
    ap.add_argument("--art-cache", help="default: the one in labClaudio's data folder")
    a = ap.parse_args(argv)
    export.check_url(a.url)
    art = Path(a.art_cache or export.default_art_cache())
    shelves, collection = export.load_sources(a.url)
    export.check_sources(shelves, collection)
    ids = [str(i["id"]) for i in export.owned_items(collection)]
    todo = missing(ids, art)
    need_c = sum(1 for v in todo.values() if v[0])
    need_v = sum(1 for v in todo.values() if v[1])
    print("Exported records: %d | missing clips: %d | missing cover: %d | records to visit: %d" % (
        len(ids), need_c, need_v, len(todo)))
    if not a.apply:
        print("Dry run: nothing requested. Use --apply --limit N.")
        return 0
    report(apply(todo, art, a.url.rstrip("/"), a.limit, a.pause))
    return 0


if __name__ == "__main__":
    sys.exit(main())
