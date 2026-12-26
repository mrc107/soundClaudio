import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export, news, page

def rel(i, cube="A1.1", **kw):
    r = {"id": i, "cube": cube, "artist": "Art " + i, "release": "Rel " + i, "label": "Lab", "catno": "C1",
         "year": "2023", "country": "DK", "styles": "Deep House; Dub Techno", "added": "2025-01-01",
         "order": 5, "section": "S", "genres": "Electronic",
         "tracks": [{"pos": "A1", "track": "T1", "artist": "", "bpm": "128.0", "source": "beatport"},
                    {"pos": "A2", "track": "T2", "artist": "X", "bpm": "127.5", "source": "x"}]}
    r.update(kw); return r

def shelves(ids=("111", "222", "333")):
    return {"cubes": [{"code": "A1.1", "unit": "A", "col": 1, "row": 1, "cube": "1",
                       "sections": [{"name": "S", "count": 3}], "ids": list(ids)}],
            "releases": {i: rel(i) for i in ids}, "needs_setup": False}

def coll(ids=("111", "222", "333", "444")):
    return {"state": "ready", "items": [{"id": i, "artist": "C" + i, "title": "CT" + i, "label": "L", "catno": "K",
                                         "year": 2024, "added": "2026-01-01", "order": 9, "store": "paid",
                                         "tracks": 0} for i in ids]}

class Build(unittest.TestCase):
    def b(self, sh=None, co=None, clips=None, covers=()):
        return export.build(sh or shelves(), co or coll(), clips or {}, set(covers), "2026-12-24")

    def test_basic_and_validates(self):
        d = self.b(covers={"111"})
        export.validate(d)
        self.assertEqual(set(d), {"version", "generated", "cubes", "records"})
        self.assertEqual(len(d["records"]), 4)
        r = d["records"][0]
        self.assertEqual(r["cover"], True)
        self.assertEqual(r["styles"], ["Deep House", "Dub Techno"])
        self.assertEqual((r["added"], export.day("x@y.z"), export.day(None)), ("2025-01-01", "", ""))
        self.assertEqual((r["genres"], r["country"], r["section"], r["title"]), (["Electronic"], "DK", "S", "Rel 111"))
        self.assertEqual(r["tracks"][0], {"pos": "A1", "title": "T1", "artist": "", "bpm": 128})
        self.assertEqual(r["tracks"][1]["bpm"], 127.5)

    def test_no_secret_keys(self):
        s = json.dumps(self.b())
        for k in ("order", "source", "store"):
            self.assertNotIn('"%s"' % k, s)

    def test_whole_collection_shelved_records_first(self):
        d = self.b(); export.validate(d)
        self.assertEqual([(r["id"], r["cube"], r["place"]) for r in d["records"]], [("111", "A1.1", 1), ("222", "A1.1", 2), ("333", "A1.1", 3), ("444", "", 0)])
        self.assertEqual((d["records"][3]["title"], d["records"][3]["tracks"]), ("CT444", []))     # owned, no crate yet

    def test_a_record_without_a_crate_keeps_its_tracks(self):
        sh = shelves(); sh["releases"]["444"] = rel("444", cube="", order=1e9)               # known to the app, in no crate
        r = export.build(sh, coll(), {}, set(), "2026-12-24")["records"][3]
        self.assertEqual((r["id"], r["cube"], r["place"], [t["bpm"] for t in r["tracks"]]), ("444", "", 0, [128, 127.5]))

    def test_place_counts_exported_only(self):
        co = coll(("111", "333"))  # 222 not owned
        d = self.b(co=co)
        places = {r["id"]: r["place"] for r in d["records"]}
        self.assertEqual(places, {"111": 1, "333": 2})
        self.assertEqual(export.skipped_ids(shelves(), co), ["222"])

    def test_bpm_rules(self):
        sh = shelves(("111",))
        sh["releases"]["111"]["tracks"] = [{"pos": "1", "track": "a", "artist": "", "bpm": b} for b in ("5", "999", "", "abc", "90")]
        d = self.b(sh=sh, co=coll(("111",)))
        self.assertEqual([t["bpm"] for t in d["records"][0]["tracks"]], [None, None, None, None, 90])

    def test_truncate(self):
        sh = shelves(("111",)); sh["releases"]["111"]["artist"] = "x" * 500
        d = self.b(sh=sh, co=coll(("111",)))
        self.assertEqual(len(d["records"][0]["artist"]), 300); export.validate(d)

    def test_players(self):
        clips = {"111": {"bandcamp": "https://bandcamp.com/EmbeddedPlayer/album=123456/size=large/", "videos": [
                    {"id": "dQw4w9WgXcQ", "title": "t", "duration": 5}, {"id": "bad", "title": "x"}]},
                 "222": {"bandcamp": "", "videos": []}, "333": "junk"}
        d = self.b(clips=clips)
        r = {x["id"]: x for x in d["records"]}
        self.assertEqual(r["111"]["bandcamp"], "123456")
        self.assertEqual(r["111"]["videos"], [{"id": "dQw4w9WgXcQ", "title": "t"}])
        self.assertEqual((r["222"]["bandcamp"], r["222"]["videos"], r["333"]["bandcamp"]), ("", [], ""))

    def test_bandcamp_track_ids(self):
        clips = {"111": {"bandcamp": "https://bandcamp.com/EmbeddedPlayer/album=123456/size=large/", "bc_tracks": [{"id": "7", "title": "One", "x": 1}, {"id": "7/..", "title": "bad"}, "junk"]},
                 "222": {"bandcamp": "", "bc_tracks": [{"id": "8", "title": "no player"}]}}
        d = self.b(clips=clips)
        r = {x["id"]: x for x in d["records"]}
        self.assertEqual((r["111"]["bc_tracks"], r["222"]["bc_tracks"]), ([{"id": "7", "title": "One"}], []))
        export.validate(d)
        for bad in ([{"id": "7a", "title": "x"}], [{"id": "7"}]):
            r["111"]["bc_tracks"] = bad
            with self.assertRaises(export.ExportError):
                export.validate(d)

    def test_non_digit_id_skipped(self):
        co = coll(("111",)); co["items"].append({"id": "../x", "artist": "a", "title": "b"})
        d = self.b(co=co)
        self.assertEqual([r["id"] for r in d["records"]], ["111"])

    def test_nested_value_stops(self):
        sh = shelves(); sh["releases"]["111"]["artist"] = {"name": "A", "email": "x@y.z"}
        with self.assertRaises(export.ExportError): self.b(sh=sh)

    def test_dupes(self):
        co = coll(("111", "111"))
        self.assertEqual(len(self.b(co=co)["records"]), 1)

class Validate(unittest.TestCase):
    def good(self):
        return export.build(shelves(), coll(), {}, set(), "2026-12-24")
    def bad(self, f):
        d = self.good(); f(d)
        with self.assertRaises(export.ExportError): export.validate(d)

    def test_extra_key(self):
        self.bad(lambda d: d["records"][0].update(added="x@y.z"))
        self.bad(lambda d: d["records"][0]["tracks"][0].update(source="x"))
        self.bad(lambda d: d["cubes"][0].update(ids=[]))
        self.bad(lambda d: d.update(extra=1))
    def test_types(self):
        self.bad(lambda d: d["records"][0].update(place="1"))
        self.bad(lambda d: d["records"][0].update(cover=1))
        self.bad(lambda d: d["records"][0].update(styles="a"))
        self.bad(lambda d: d["records"][0].update(artist=5))
    def test_values(self):
        self.bad(lambda d: d["records"][0].update(id="12a"))
        self.bad(lambda d: d["records"][0].update(id="1\n"))
        self.bad(lambda d: d["records"][0].update(id="\u0661"))
        self.bad(lambda d: d["records"][0].update(bandcamp="12a"))
        self.bad(lambda d: d["records"][0].update(videos=[{"id": "short", "title": ""}]))
        self.bad(lambda d: d["records"][0].update(artist="x" * 301))
        self.bad(lambda d: d["records"][0]["tracks"][0].update(bpm=500))
        self.bad(lambda d: d["records"][0]["tracks"][0].update(bpm=True))
        self.bad(lambda d: d.update(version=2))
    def test_missing_key(self):
        self.bad(lambda d: d["records"][0].pop("label"))

def fake_env(tmp, covers=("111",)):
    art = tmp / "art"; art.mkdir()
    for c in covers: (art / (c + ".jpg")).write_bytes(b"jpg")
    return art

def run(tmp, *args, sh=None, co=None):
    art = tmp / "art" if (tmp / "art").exists() else fake_env(tmp)
    sources = (sh or shelves(), co or coll())
    nf = tmp / "art/news.json"; nf.write_text(json.dumps(news_file([news.card(link_row(), [])])))
    argv = ["--art-cache", str(art), "--news", str(nf), "--out", str(tmp / "dist"), *args]
    with mock.patch.object(export, "load_sources", return_value=sources):
        return export.main(argv)

class Cli(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.tmp = Path(self._t.name)
    def tearDown(self): self._t.cleanup()

    def test_dry_run_writes_nothing(self):
        self.assertEqual(run(self.tmp), 0)
        self.assertFalse((self.tmp / "dist").exists())

    def test_write_and_swap(self):
        self.assertEqual(run(self.tmp, "--write"), 0)
        dist = self.tmp / "dist"
        data = json.loads((dist / "data/collection.json").read_text())
        self.assertEqual(len(data["records"]), 4)
        self.assertTrue(all((dist / n).exists() for n in ("collection.html", "shelves.html", "news.html", "home.html", "get.html")))
        self.assertTrue((dist / "covers/111.jpg").exists())
        self.assertFalse((dist / "covers/222.jpg").exists())
        self.assertEqual(run(self.tmp, "--write"), 0)
        self.assertTrue((self.tmp / "dist.previous/data/collection.json").exists())
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir() if "new" in p.name), [])

    def test_refuse_unrelated_out(self):
        fake_env(self.tmp)
        (self.tmp / "dist").mkdir(); (self.tmp / "dist/precious.txt").write_text("x")
        self.assertNotEqual(run(self.tmp, "--write"), 0)
        self.assertTrue((self.tmp / "dist/precious.txt").exists())

    def test_empty_out_ok(self):
        fake_env(self.tmp); (self.tmp / "dist").mkdir()
        self.assertEqual(run(self.tmp, "--write"), 0)
        self.assertEqual(run(self.tmp, "--write"), 0)      # and again: the empty folder must not become "previous"
        self.assertEqual(run(self.tmp, "--write"), 0)

    def test_only_the_known_files_go_online(self):
        self.assertEqual(run(self.tmp, "--write"), 0)
        d = self.tmp / "dist"
        self.assertEqual(sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file()),
                         sorted(page.OUTPUT + ["data/collection.json", "data/news.json", "covers/111.jpg"]))

    def test_main_validates_and_checks_sources(self):
        with mock.patch.object(export, "validate", side_effect=export.ExportError("no")):
            self.assertEqual(run(self.tmp, "--write"), 1)
        self.assertEqual(run(self.tmp, "--write", co=dict(coll(), state="loading")), 1)
        self.assertFalse((self.tmp / "dist").exists())

    def test_gutted_data_refused(self):
        run(self.tmp, "--write")
        sh = shelves(); [r.update(tracks=[]) for r in sh["releases"].values()]
        self.assertEqual(run(self.tmp, "--write", sh=sh), 1)      # same records, no tracks
        (self.tmp / "art/111.jpg").unlink()
        self.assertEqual(run(self.tmp, "--write"), 1)             # covers gone

    def test_missing_art_folder_refused(self):
        self.assertEqual(run(self.tmp, "--art-cache", str(self.tmp / "nope")), 1)

    def test_failed_swap_puts_old_copy_back(self):
        run(self.tmp, "--write"); real = os.rename
        def boom(a, b):
            if ".new." in str(a): raise OSError("disk")
            return real(a, b)
        with mock.patch.object(export.os, "rename", boom):
            self.assertEqual(run(self.tmp, "--write"), 1)
        self.assertTrue((self.tmp / "dist/data/collection.json").exists())
        self.assertEqual([p.name for p in self.tmp.iterdir() if p.name.startswith("dist.")], [])

    def test_symlink_out_and_cover(self):
        art = fake_env(self.tmp)
        (self.tmp / "real").mkdir(); os.symlink(self.tmp / "real", self.tmp / "dist")
        self.assertEqual(run(self.tmp, "--write"), 1)
        os.symlink("/etc/hosts", art / "222.jpg"); (art / "333.jpg").write_bytes(b"")
        self.assertEqual(export.read_cache(art, ["111", "222", "333"])[1], {"111"})

    def test_shrink_refused(self):
        run(self.tmp, "--write")
        small = coll(("111",))
        self.assertNotEqual(run(self.tmp, "--write", sh=shelves(("111",)), co=small), 0)
        self.assertEqual(run(self.tmp, "--write", "--allow-shrink", sh=shelves(("111",)), co=small), 0)
        data = json.loads((self.tmp / "dist/data/collection.json").read_text())
        self.assertEqual(len(data["records"]), 1)

    def test_changed_app_page_stops_and_leaves_nothing(self):
        ui = self.tmp / "ui"; ui.mkdir()
        (ui / "tracker").mkdir(); (ui / "fonts").mkdir()
        for n in page.AS_IS + [n for n, _ in page.SHARED] + [p["src"] for p in page.PAGES]: (ui / n).write_bytes((page.UI / n).read_bytes())
        f = ui / "shelves.html"; f.write_text(f.read_text().replace("Date added", "Bought on"))
        self.assertEqual(run(self.tmp, "--write", "--ui", str(ui)), 1)
        self.assertFalse((self.tmp / "dist").exists())
        self.assertEqual([p.name for p in self.tmp.iterdir() if "new" in p.name], [])
        f.unlink(); os.symlink("/etc/hosts", f)
        self.assertEqual(run(self.tmp, "--write", "--ui", str(ui)), 1)

    def test_stop_conditions(self):
        for sh, co in ((dict(shelves(), needs_setup=True), None), (dict(shelves(), releases={}), None),
                       (None, dict(coll(), state="loading")), (None, dict(coll(), items=[]))):
            with self.assertRaises(export.ExportError):
                export.check_sources(sh or shelves(), co or coll())

    def test_remote_url_refused(self):
        with self.assertRaises(SystemExit):
            export.main(["--url", "http://example.com:8766"])

    def test_diff(self):
        run(self.tmp, "--write")
        old = json.loads((self.tmp / "dist/data/collection.json").read_text())
        new = export.build(shelves(("111", "222", "555")), coll(("111", "222", "333", "555")), {}, set(), "2026-12-25")
        a, r, c = export.diff(old, new)
        self.assertEqual((len(a), len(r)), (1, 1))

class Fixes(unittest.TestCase):
    def test_split_list_takes_text_or_a_list_only(self):
        self.assertEqual(export.split_list("House; Dub;"), ["House", "Dub"])
        self.assertEqual(export.split_list(["House", "Dub"]), ["House", "Dub"])
        self.assertEqual(export.split_list(None), [])
        for bad in ({"email": "x@y.z"}, [{"email": "x@y.z"}]):
            with self.assertRaises(export.ExportError): export.split_list(bad)

    def test_new_or_renamed_control_stops(self):
        src = (page.UI / "shelves.html").read_text(encoding="utf-8")
        saved = (page.HERE / "site/controls.txt").read_text(encoding="utf-8")
        page.check_controls(src, saved)
        for changed in (src.replace("data-print", "data-paper"), src.replace("</body>", '<button data-delete="1">x</button></body>'),
                        src.replace("</body>", '<script src="/ui/new.js"></script></body>'), src.replace('id="undo"', 'id="back"')):
            self.assertNotEqual(changed, src)
            with self.assertRaises(page.PageError): page.check_controls(changed, saved)

    def test_every_page_checks_its_own_controls(self):
        for p in page.PAGES:
            src = (page.UI / p["src"]).read_text(encoding="utf-8")
            saved = (page.HERE / "site" / p["controls"]).read_text(encoding="utf-8")
            page.check_controls(src, saved, p["name"])
            with self.assertRaises(page.PageError): page.check_controls(src + '<button data-delete="1">x</button>', saved, p["name"])


class Page(unittest.TestCase):
    """The shared pages are labClaudio's own pages: check the result of the real files."""
    def make(self, p):
        return page.make((page.UI / p["src"]).read_text(encoding="utf-8"), p)

    def test_every_page(self):
        for p in page.PAGES:
            html, script = self.make(p)
            for gone in ("<script>", "onerror=", "googleapis", "gstatic"): self.assertNotIn(gone, html, p["name"])
            self.assertNotIn("/shelves/art", script)
            self.assertRegex(html, r'<body class="[^"]*shared">')
            self.assertIn('content="noindex,nofollow"', html)
            self.assertLess(html.index("/ui/readonly.js"), html.index('src="/%s"' % p["js"]))
            for src in __import__("re").findall(r'(?:src|href)="/(ui/[^"#]+)"', html):          # nothing on the page points at a file that is not online
                if not src.endswith(".html"): self.assertIn(src, page.OUTPUT, p["name"])

    def test_the_shops_tab_is_news_here(self):
        shell = page.swap((page.UI / "shell.js").read_text(encoding="utf-8"), page.SHELL, "navigation")
        self.assertIn('name: "News", href: "/news"', shell); self.assertNotIn('"Shops"', shell)
        html, script = self.make(page.TRACKER)
        self.assertIn('href="/news"', html); self.assertNotIn("'/tracker'", script)
        search = page.swap((page.UI / "search.js").read_text(encoding="utf-8"), page.SEARCH, "search")
        self.assertIn('href="/news?card=', search); self.assertNotIn('"/tracker?', search)

    def test_the_looks_go_along(self):
        for p in page.PAGES: self.assertIn('href="/ui/looks.css"', self.make(p)[0], p["name"])
        css = (page.UI / "looks.css").read_text(encoding="utf-8")
        for f in __import__("re").findall(r"url\(/(ui/[^)]+)\)", css): self.assertIn(f, page.OUTPUT)
        self.assertIn("looksHtml()", self.make(page.COLLECTION)[1])                  # the start page has the picker: there is no Settings here

    def test_the_start_page_is_the_apps_own(self):
        _, script = self.make(page.COLLECTION)
        self.assertIn("Marco's records", script); self.assertIn('href="/get"', script)
        self.assertNotIn('"/tracker', script.split("function homePage", 1)[1].split("\nfunction ", 1)[0])
        self.assertIn('location.pathname === "/" ? "" : "collection"', script)

    def test_shelves(self):
        html, script = self.make(page.SHELVES)
        for gone in ('src="/ui/shelf-bandcamp', 'src="/ui/shelf-digital'): self.assertNotIn(gone, html)
        for gone in ("BPM source\", 1", '"Digital"'): self.assertNotIn(gone, script)
        css = (page.HERE / "site/readonly.css").read_text()
        for ctl in ("#dgbox", "#srcbox", 'data-facet="tag"', "#undo", "#editlink", "#bcbtn", "#mv", "[data-move]", "[data-print]", "#tray", "[data-editbpm]",
                    "[data-go]", ".card .acts", "#sendmode", "#syncPanel", "#nmPanel", ".views a:not(#vInbox)"): self.assertIn(ctl, css)

    def test_collection_has_no_label_status_or_queue(self):
        _, script = self.make(page.COLLECTION)
        self.assertNotIn('"Label status"', script)
        self.assertNotIn("  loadQueue(); S.cview", script)

    def test_new_releases_cannot_act(self):
        _, script = self.make(page.TRACKER)
        self.assertIn("function act(i, a) {\n  return;", script)
        self.assertNotIn("? 'tracker' : 'inbox'", script)                    # no address opens Orders


def link_row(**kw):
    r = {"id": "L1", "status": "wishlist", "url": "https://shop.example/r/some-record?token=SECRET&v=2", "host": "shop.example", "kind": "store", "title": "A - B",
         "context": "mail words", "catno": "C1", "genres": "dub", "personal": "yes", "priority": "", "image": "https://shop.example/a.jpg", "deejay_url": "",
         "received": "2026-12-20T10:11:12Z", "price": "12.5", "currency": "EUR", "price_src": "mail", "subject": "private subject", "msg_id": "abc", "notes": "private note"}
    r.update(kw); return r

def news_file(cards): return {"version": 1, "generated": "2026-12-24", "cards": cards}

class News(unittest.TestCase):
    def test_bandcamp_answers_from_before_the_page_player_are_asked_again(self):
        row = {"id": "L1", "url": "https://shop.example/1", "title": "A", "mp3s": "", "deejay_mp3s": None}
        old = lambda r: __import__("hashlib").sha256("\n".join(str(r[k] or "") for k in ("id", "url", "title", "mp3s", "deejay_mp3s")).encode()).hexdigest()
        self.assertEqual(news.cache_key(row), old(row))                              # every other shop keeps its saved answer
        for u in ("https://x.bandcamp.com/album/y", "https://bandcamp.com/album/y"): self.assertNotEqual(news.cache_key(dict(row, url=u)), old(dict(row, url=u)))
        self.assertEqual(news.cache_key(dict(row, url="https://notbandcamp.com/a")), old(dict(row, url="https://notbandcamp.com/a")))

    def test_only_the_agreed_fields(self):
        c = news.card(link_row(), [{"src": "shop", "tracks": [{"title": "One", "mp3": "https://shop.example/1.mp3", "dur": 61.4, "x": "y"}], "secret": 1}])
        news.validate(news_file([c]))
        s = json.dumps(c)
        for gone in ("SECRET", "private", "abc", "wishlist", "mail words", "10:11", "L1", "secret", "12.5"): self.assertNotIn(gone, s)
        self.assertEqual((c["url"], c["received"], c["tip"]), ("https://shop.example/r/some-record?v=2", "2026-12-20", True))
        self.assertEqual(c["sources"], [{"src": "shop", "tracks": [{"title": "One", "mp3": "https://shop.example/1.mp3", "dur": 61}]}])
        self.assertEqual(news.card(link_row(price_src="ld shop.example"), [])["price"], "12.5")      # the shop's public price may go

    def test_a_loose_phrase_from_the_mail_is_replaced_by_the_shops_name(self):
        for url, want in (("https://www.vinylfuture.com/Overt_Byeffect_EP_MCRV020_Vinyl__1252093/lang_it", "Overt Byeffect EP MCRV020"),
                          ("https://www.discogs.com/release/2010993-Batteaux-Batteaux", "Batteaux Batteaux"),
                          ("https://www.juno.co.uk/products/bob-james-two-vinyl/1198915-01/", "Bob James Two"), ("https://www.discogs.com/release/190117", "shop.example")):
            self.assertEqual(news.title(link_row(title="big tip", context="big tip", url=url)), want)
        self.assertEqual(news.title(link_row(title="", context="mail words", url="https://www.juno.co.uk/products/bob-james-two-vinyl/1/")), "Bob James Two")

    def test_players(self):
        self.assertIsNone(news.source({"src": "x", "embed": "https://evil.example/"}))
        self.assertIsNone(news.source({"src": "x", "tracks": [{"title": "a", "mp3": "https://dl.dropbox.com/a.mp3?rlkey=1&dl=1"}]}))      # a private share link
        self.assertIsNone(news.source({"src": "x", "tracks": [{"title": "a", "mp3": "http://shop.example/a.mp3"}]}))
        self.assertEqual(news.source({"src": "y", "embed": "https://www.youtube.com/embed/abc", "live": 1}), {"src": "y", "embed": "https://www.youtube.com/embed/abc"})

    def test_private_share_links_never_go_out(self):
        for u in ("https://soundcloud.com/a/b/s-AbC123", "https://soundcloud.com/a/sets/b/s-AbC123?si=1", "https://samply.app/p/abc", "https://www.dropbox.com/s/key/a.mp3?dl=1",
                  "https://dl.dropbox.com/a.mp3", "https://soundcloud.com/a/b%2Fs-AbC123", "https://drive.google.com/file/d/x"):
            self.assertEqual((news.link(u), news.clip(u), news.image(u)), ("", "", ""), u)
        for e in ("https://w.soundcloud.com/player/?url=https%3A%2F%2Fsoundcloud.com%2Fa%2Fb%2Fs-AbC123&auto_play=false", "https://w.soundcloud.com/player/?url=https%253A%252F%252Fsoundcloud.com%252Fa%252Fs-AbC123",
                  "https://w.soundcloud.com/player/?url=x&secret_token=s-1"):
            self.assertIsNone(news.source({"src": "soundcloud", "embed": e}), e)
            with self.assertRaises(news.NewsError): news.validate(news_file([{**news.card(link_row(), []), "sources": [{"src": "x", "embed": e}]}]))
        ok = "https://soundcloud.com/label/sets/some-s-record"
        self.assertEqual(news.link(ok), ok)
        self.assertIsNotNone(news.source({"src": "soundcloud", "embed": "https://w.soundcloud.com/player/?url=https%3A%2F%2Fsoundcloud.com%2Flabel%2Fs-ok-not".replace("s-ok-not", "track")}))

    def test_a_loose_phrase_on_a_player_card(self):
        self.assertEqual(news.title(link_row(kind="soundcloud", title="killer reissue", context="killer reissue")), "SoundCloud track")
        self.assertEqual(news.title(link_row(kind="soundcloud", title="A B - The EP", context="A B - The EP")), "A B - The EP")

    def test_validate_refuses(self):
        good = news.card(link_row(), [])
        for change in ({"notes": "x"}, {"url": "javascript:alert(1)"}, {"url": "https://a.b/?token=1"}, {"title": "write to x@y.example"}, {"tip": "yes"},
                       {"sources": [{"src": "x", "embed": "https://evil.example/"}]}, {"id": "L1"}, {"received": "yesterday"}):
            with self.assertRaises(news.NewsError, msg=str(change)): news.validate(news_file([{**good, **change}]))
        with self.assertRaises(news.NewsError): news.validate(news_file([good, good]))

    def test_missing_news_stops_the_export(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(run(Path(t), "--write", "--news", str(Path(t) / "none.json")), 1)
            self.assertFalse((Path(t) / "dist").exists())

if __name__ == "__main__":
    unittest.main()
