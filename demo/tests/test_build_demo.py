"""python3 -m unittest discover -s demo/tests   (made-up data only)"""
import json
import sqlite3
import sys
import tempfile
import types
import unittest
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HUB / "demo"))
import build_demo as B  # noqa: E402

SECRETS = [b"boss@shop.example", b"me@mail.example", b"abc123thread", b"mail.google.com", b"PRIVATEKEY", b"dropbox", b"gave me this price", b"77.70", b"owes", b"Pat said",
           b"ciao amico", b"Bob 20/12", b"MyWord", b"mydiscogs", b"boss/label", b"quote from the mail", b"still owes", b"questi sono", b"4711", b"KEY-FROM", b"confirmed", b"DO NOT SHARE", b"from Anna"]


def fill(db):
    from tracker import store
    s = store.Store(db)
    s.set_setting("MAIL_ADDRESS", "me@mail.example")
    s.set_setting("SETTINGS", json.dumps({"shops": [{"email": "boss@shop.example", "name": "Good Shop", "order": "web", "cart": "https://shop.example/?key=PRIVATEKEY"}],
                                          "tasteLabels": ["boss/label"], "personalWord": "MyWord", "discogsUser": "mydiscogs"}))
    s.set_setting("pending_mail_actions", json.dumps([{"thread_id": "abc123thread"}]))
    base = {"host": "shop.example", "kind": "store", "msg_id": "abc123thread", "thread_ids": "abc123thread", "subject": "ciao amico", "notes": "owes", "draft_id": "abc123thread",
            "received": "2026-12-01T10:11:12Z", "shop": "boss@shop.example"}
    with s.transaction() as tx:
        tx.upsert("Links", dict(base, id="L1", status="open", url="https://shop.example/A_Good_Record_AB1?utm=x&k=PRIVATEKEY", title="A - Good Record", context="ciao amico, take this",
                                price="77.70", price_src="mail: gave me this price", mp3s="https://shop.example/1.mp3\nhttps://www.dropbox.com/s/PRIVATEKEY/2.mp3"))
        tx.upsert("Links", dict(base, id="L2", status="ordered", url="https://shop.example/b", title="B - Two", price="12.50", currency="EUR", price_src="ld x"))
        tx.upsert("Links", dict(base, id="L3", status="open", url="https://soundcloud.com/x/y/s-PRIVATEKEY", title="C"))
        tx.upsert("Releases", {"key": "K1", "status": "paid", "artist": "A", "title": "Good Record", "price": "15 EUR", "price_charged": "14.80", "promo_link": "https://mail.google.com/x",
                               "order_link": "https://mail.google.com/y", "notes": "Pat said yes", "highlight": "quote from the mail", "expected_arrival": "2027 (Bob 20/12)",
                               "other_links": "https://hardwax.com/1?mc_eid=PRIVATEKEY https://www.dropbox.com/s/PRIVATEKEY questi sono", "clone": "https://clone.nl/x?customer=4711",
                               "discogs": "https://www.discogs.com/search/?q=A+Good+Record&type=release&t=PRIVATEKEY"})
        tx.upsert("Releases", {"key": "KEY-FROM-SUBJECT", "status": "promo", "title": "questi sono per te"})
        tx.upsert("Releases", {"key": "KEY-FROM-SUBJECT2", "status": "ordered", "title": "questi sono per te", "catno": "ABC1"})
    c = sqlite3.connect(db)
    with c:
        c.execute("insert into Totali (date,total_stated,unmatched,raw,link,message_id) values ('2026-12-05','135','ciao amico','owes','https://mail.google.com/z','abc123thread')")
        c.execute("insert into Arrivals (date,as_written,price,totale_link) values ('2026-12-05','good rec from Anna','14.80','https://mail.google.com/z')")
        c.execute("update Arrivals set matched_key='K1', matched_release='A - Good Record', confidence='high', action='marked (Pat confirmed)'")
        c.execute("insert into Arrivals (date,as_written,price,totale_link) values ('2026-12-05','Pat still owes me','20','https://mail.google.com/z')")
        c.execute("insert into Lists (date,subject,summary,link) values ('2026-12-05','ciao amico','Pat said','https://mail.google.com/z')")
        c.execute("insert into _processed (message_id) values ('abc123thread')")
    c.close()


def files(d):
    (d / "arrivals" / "art_cache").mkdir(parents=True)
    (d / "shelf").mkdir()
    (d / "records_v9.csv").write_text("old")
    (d / "records_v10.csv").write_text("id,title\n1,x")
    (d / "records_v11.csv.bak_1").write_text("no")
    (d / "arrivals" / "scan_tokens.csv").write_text("SCANCODE")
    (d / "labclaudio.toml").write_text("user")
    (d / "labels_store" / "89x36").mkdir(parents=True)
    (d / "labels_store" / "89x36" / "1.pdf").write_bytes(b"%PDF-1")
    (d / "labels_store" / "89x36" / "1.fp").write_text("f00")
    (d / "labels_store" / "notes.txt").write_text("SCANCODE")
    (d / "shelf" / "shelf_plan.csv").write_text("x")
    (d / "shelf" / "digital_cache.json").write_text(json.dumps({"tracks": {"1|A1": {"quality": "aiff", "path_hint": "promo DO NOT SHARE.aiff"}}, "releases": {}}))
    (d / "arrivals" / "bpm_field_log.csv").write_text("bought from Anna")
    (d / "arrivals" / "art_cache" / "1.jpg").write_bytes(b"\xff\xd8")
    (d / "arrivals" / "art_cache" / "1.json").write_text(json.dumps({"id": 1, "title": "x", "notes": "write to label@label.example", "community": {"contributors": [{"username": "someone"}]}}))


class Demo(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.d = Path(self.td.name).resolve()
        (self.d / "live").mkdir()
        files(self.d / "live")
        fill(self.d / "live.db")
        self.addCleanup(self.td.cleanup)

    def seed(self, **k):
        s = self.d / "seed"
        return s, B.make_seed(s, self.d / "live", self.d / "live.db", self.d / "none.json", stamp="t1", **k)

    def test_nothing_private_is_left_not_even_in_the_raw_file(self):
        before = (self.d / "live.db").read_bytes()
        s, counts = self.seed()
        raw = b"".join(p.read_bytes() for p in s.rglob("*") if p.is_file())
        for x in SECRETS + [b"SCANCODE", b"label.example", b"someone"]:
            self.assertNotIn(x, raw, x)
        self.assertEqual((counts["Links"], counts["left out"], counts["Releases"], counts["covers"]), (2, 1, 2, 1))
        self.assertEqual((self.d / "live.db").read_bytes(), before)

    def test_what_the_pages_need_is_there(self):
        s, _ = self.seed()
        self.assertEqual(sorted(str(p.relative_to(s)) for p in s.rglob("*") if p.is_file()), sorted([
            "BUILD", "tracker.db", "data/news_sources.json", "data/records_v10.csv", "data/shelf/shelf_plan.csv", "data/shelf/digital_cache.json", "data/arrivals/state.json",
            "data/arrivals/art_cache/1.jpg", "data/arrivals/art_cache/1.json", "data/labels_store/89x36/1.pdf", "data/labels_store/89x36/1.fp"]))
        from tracker import api, store
        a = api.Api(store.Store(s / "tracker.db"))
        got = a.api_list()
        self.assertEqual((got["setup"], got["mail"]), (False, False))
        cards = {c["id"]: c for c in got["cards"]}
        self.assertEqual((cards["L1"]["title"], cards["L1"]["url"], cards["L1"]["price"], cards["L1"]["shop"], cards["L1"]["orderVia"]),
                         ("A - Good Record", "https://shop.example/A_Good_Record_AB1", "", "Good Shop", "web"))
        self.assertEqual((cards["L2"]["price"], cards["L2"]["currency"]), ("12.50", "EUR"))
        t = a.api_tracker()
        self.assertEqual(t["releases"][0]["expected_arrival"], "2027")
        self.assertEqual(t["releases"][0]["other_links"], "https://hardwax.com/1")
        self.assertEqual(t["releases"][0]["discogs"], "https://www.discogs.com/search/?q=A+Good+Record&type=release")
        self.assertEqual({x["title"] for x in t["releases"]}, {"Good Record", "ABC1"})
        self.assertEqual(t["totali"][0]["total_stated"], "135")
        w = a.tot_data()["weeks"][0]                       # the bills page still shows its lines, matched to the order
        self.assertEqual([(x["release"], x["as_written"], x["paid"]) for x in w["items"]], [("A – Good Record", "", 14.8), ("", "Record", 20.0)])

    def test_the_scan_stops_the_build(self):
        for text in ("a@b.example", "/Users/x/y", "https://mail.google.com/1", "https://we.tl/t-1", "tokentoken"):
            (self.d / "live" / "rpm_sides.csv").write_text(text)
            with self.assertRaises(B.DemoError, msg=text):
                B.make_seed(self.d / ("s" + str(abs(hash(text)))), self.d / "live", self.d / "live.db", self.d / "none.json", {"TokenToken"}, "t")

    def test_the_app_gets_its_own_name_and_the_switch(self):
        import build_mac_app as real
        M = types.SimpleNamespace(LAUNCHER=real.LAUNCHER, APP_NAME="", BUNDLE_ID="", zip_name=None)
        B.dress(M)
        self.assertNotEqual(M.BUNDLE_ID, real.BUNDLE_ID)
        a, b, c = (M.LAUNCHER.index(x) for x in ("LABCLAUDIO_DEMO=1", 'export HOME="$HOME/Library', 'exec "$PY"'))
        self.assertTrue(a < b < c)
        self.assertEqual((M.zip_name("1", "arm64"), M.zip_name("1", "x86_64")), ("soundClaudio-Demo-Apple-chip.zip", "soundClaudio-Demo-Intel.zip"))
        with self.assertRaises(B.DemoError):
            B.dress(types.SimpleNamespace(LAUNCHER="something else"))


if __name__ == "__main__":
    unittest.main()
