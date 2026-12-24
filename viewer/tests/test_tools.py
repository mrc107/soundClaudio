import json, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import fetch_links, preview
import urllib.request, threading, http.client

class Fetch(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.art = Path(self._t.name)
    def tearDown(self): self._t.cleanup()

    def test_missing(self):
        (self.art / "1.clips.json").write_text("{}"); (self.art / "1.jpg").write_bytes(b"x")
        (self.art / "2.clips.json").write_text("{}"); (self.art / "2.none").write_bytes(b"")
        (self.art / "3.jpg").write_bytes(b"x")
        m = fetch_links.missing(["1", "2", "3", "4"], self.art)
        self.assertEqual(m, {"3": (True, False), "4": (True, True)})

    def test_host_check(self):
        for u in ("http://example.com", "http://127.0.0.1.evil.com", "http://user@evil.com", "ftp://127.0.0.1"):
            with self.assertRaises(SystemExit): fetch_links.check_url(u)
        fetch_links.check_url("http://127.0.0.1:8766"); fetch_links.check_url("http://localhost:8766")

    def apply(self, ids, responder, limit=10):
        calls = []
        def get(url, timeout):
            calls.append(url)
            return responder(url)
        with mock.patch.object(fetch_links, "http_get", get):
            s = fetch_links.apply(ids, self.art, "http://127.0.0.1:8766", limit, 0, sleep=lambda s: None)
        return s, calls

    def test_apply_ok(self):
        def resp(url):
            i = url.split("id=")[1]
            if "/clips" in url: (self.art / (i + ".clips.json")).write_text(json.dumps({"bandcamp": "", "videos": [{"id": "a" * 11}]}))
            else: (self.art / (i + ".jpg")).write_bytes(b"x")
            return 200, {}
        s, calls = self.apply({"1": (True, True)}, resp)
        self.assertEqual(calls[0].split("?")[0].split("/")[-1], "clips")
        self.assertEqual(s["videos"], 1); self.assertEqual(s["covers"], 1); self.assertEqual(s["failures"], 0)

    def test_incomplete_not_failure(self):
        s, _ = self.apply({"1": (True, False)}, lambda u: (200, {}))
        self.assertEqual(s["incomplete"], 1); self.assertEqual(s["failures"], 0)

    def test_stop_after_five_failures(self):
        ids = {str(i): (True, True) for i in range(1, 10)}
        s, calls = self.apply(ids, lambda u: (500, {}))
        self.assertEqual(s["failures"], 5); self.assertEqual(len(calls), 5)

    def test_error_key_and_art_404(self):
        def resp(url):
            if "/clips" in url: return 200, {"error": "boom"}
            return 404, {}
        s, _ = self.apply({"1": (True, False)}, resp)
        self.assertEqual(s["failures"], 1)
        s, _ = self.apply({"2": (False, True)}, resp)
        self.assertEqual((s["no_cover"], s["incomplete"]), (0, 1))     # 404 with nothing saved: not sure
        (self.art / "3.none").write_text("")
        s, _ = self.apply({"3": (False, True)}, resp)
        self.assertEqual(s["no_cover"], 1)

    def test_stops_when_answers_save_nothing(self):
        ids = {str(i): (True, True) for i in range(1, 100)}
        s, calls = self.apply(ids, lambda u: (404 if "/art" in u else 200, {}), limit=99)
        self.assertEqual((s["done"], s["stopped"]), (fetch_links.MAX_SOFT, 1))

    def test_main_dry_run_and_host_guard(self):
        item = {"id": "1"}
        with mock.patch.object(fetch_links.export, "load_sources", return_value=({}, {"items": [item]})), \
             mock.patch.object(fetch_links.export, "check_sources"), \
             mock.patch.object(fetch_links, "http_get", side_effect=AssertionError("a dry run must not ask")) as g:
            self.assertEqual(fetch_links.main(["--art-cache", str(self.art)]), 0)
            g.assert_not_called()
            with self.assertRaises(SystemExit): fetch_links.main(["--url", "http://example.com"])

    def test_limit(self):
        ids = {str(i): (False, True) for i in range(1, 6)}
        s, calls = self.apply(ids, lambda u: (404, {}), limit=2)
        self.assertEqual(len(calls), 2)

class Preview(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.d = Path(self._t.name)
        (self.d / "dist/sub").mkdir(parents=True); (self.d / "dist/home.html").write_text("hi"); (self.d / "dist/collection.html").write_text("co"); (self.d / "dist/shelves.html").write_text("sh")
        (self.d / "dist/sub/a.txt").write_text("a"); (self.d / "secret.txt").write_text("s")
        self.srv = preview.make_server(self.d / "dist", 0)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
    def tearDown(self):
        self.srv.shutdown(); self.srv.server_close(); self._t.cleanup()
    def req(self, method, path):
        c = http.client.HTTPConnection("127.0.0.1", self.port); c.request(method, path)
        r = c.getresponse(); return r.status, r.read()
    def test_serves(self):
        self.assertEqual(self.req("GET", "/"), (200, b"hi"))
        self.assertEqual(self.req("GET", "/collection?x=1"), (200, b"co"))
        self.assertEqual(self.req("GET", "/shelves"), (200, b"sh"))
        self.assertEqual(self.req("GET", "/sub/a.txt")[0], 200)
        self.assertEqual(self.req("HEAD", "/")[0], 200)
    def test_no_listing_no_escape_no_post(self):
        self.assertEqual(self.req("GET", "/sub/")[0], 404)
        self.assertEqual(self.req("GET", "/../secret.txt")[0], 404)
        self.assertEqual(self.req("GET", "/%2e%2e/secret.txt")[0], 404)
        self.assertEqual(self.req("POST", "/")[0], 405)
        (self.d / "dist/link.txt").symlink_to(self.d / "secret.txt")
        self.assertEqual(self.req("GET", "/link.txt")[0], 404)
    def test_bound_local(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")

if __name__ == "__main__":
    unittest.main()
