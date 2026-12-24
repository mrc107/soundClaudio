import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export, page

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
        self.assertEqual(len(d["records"]), 3)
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

    def test_only_records_on_a_shelf(self):
        self.assertEqual([r["id"] for r in self.b()["records"]], ["111", "222", "333"])     # 444 is owned but not shelved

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
    argv = ["--art-cache", str(art), "--out", str(tmp / "dist"), *args]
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
        self.assertEqual(len(data["records"]), 3)
        self.assertTrue((dist / "index.html").exists())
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
                         sorted(page.OUTPUT + ["data/collection.json", "covers/111.jpg"]))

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
        for n in page.AS_IS + ["shelves.html"]: (ui / n).write_bytes((page.UI / n).read_bytes())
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

    def test_shelves_tab_opens_the_shared_page(self):
        with tempfile.TemporaryDirectory() as t:
            page.build(page.UI, page.HERE / "site", Path(t) / "d")
            js = (Path(t) / "d/ui/shell.js").read_text()
            self.assertIn('name: "Shelves", href: "/"', js)
            self.assertNotIn('href: "/shelves"', js)


class Page(unittest.TestCase):
    """The shared page is labClaudio's own Shelves page: check the result of the real files."""
    def test_real_page(self):
        html, script = page.make((page.UI / "shelves.html").read_text(encoding="utf-8"))
        for gone in ('src="/ui/shelf-bandcamp', 'src="/ui/shelf-digital', "<script>", "onerror"): self.assertNotIn(gone, html + script)
        for gone in ("BPM source\", 1", '"Digital"', "/shelves/art"): self.assertNotIn(gone, script)
        self.assertIn('<body class="sc-base shared">', html)
        self.assertLess(html.index("/ui/readonly.js"), html.index("/ui/shelves.js"))
        css = (page.HERE / "site/readonly.css").read_text()
        for ctl in ("#dgbox", "#srcbox", 'data-facet="tag"', "#undo", "#editlink", "#bcbtn", "#mv", "[data-move]", "[data-print]"): self.assertIn(ctl, css)

if __name__ == "__main__":
    unittest.main()
