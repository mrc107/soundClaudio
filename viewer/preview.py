#!/usr/bin/env python3
"""Show viewer/dist/ on 127.0.0.1 for checking. No login. Never deploy this."""
import argparse, http.server, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def make_server(root, port):
    root = Path(root).resolve()

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(root), **kw)

        def translate_path(self, path):
            p = path.split("?")[0]
            path = {"/": "/home.html", "/collection": "/collection.html", "/shelves": "/shelves.html", "/news": "/news.html", "/get": "/get.html"}.get(p, path)   # like the worker
            p = Path(super().translate_path(path)).resolve()
            if p != root and root not in p.parents:
                return str(root / "__nope__")
            return str(p)

        def list_directory(self, path):
            self.send_error(404)

        def do_GET(self):
            if self.path == "/data/switches.json":           # the worker answers this one: which pages this person may open
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(b'["collection","news"]'); return
            if self.path.split("?")[0].endswith("/") and self.path.split("?")[0] != "/":
                return self.send_error(404)  # no directory listings
            super().do_GET()

        def _no(self):
            self.send_error(405)

        do_POST = do_PUT = do_DELETE = do_PATCH = do_OPTIONS = _no

    return http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=8790)
    ap.add_argument("--dist", default=str(HERE / "dist"))
    a = ap.parse_args(argv)
    if not Path(a.dist).is_dir():
        sys.exit("No %s folder yet. Run export.py --write first." % a.dist)
    srv = make_server(a.dist, a.port)
    print("Preview at http://127.0.0.1:%d/  (no login, for checking only, never deploy this)" % srv.server_address[1])
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
