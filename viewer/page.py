#!/usr/bin/env python3
"""Make the shared pages (Collection, Shelves, New releases) from labClaudio's own pages (arrivals/ui/), without the edit controls.

The pages are never copied by hand: every export starts again from the app's files, so the shared site follows the app.
Each change below must match exactly once. If the app's page changes so that one no longer fits, the export stops and says which.
"""
import re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "download"))
import getpage                                                                   # noqa: E402  the public page /get
UI = HERE.parent / "labClaudio/arrivals/ui"
AS_IS = ["sound.css", "nav.css", "logo.svg", "shelf-filter.js", "tracker/juno-clips.js", "tracker/vinylfuture-clips.js",
         "tracker/preload-queue.js", "tracker/inbox-keys.js", "tracker/time-filter.js"]      # copied from the app, unchanged
OURS = ["readonly.js", "readonly.css", "home.css", "home.js"]                    # viewer/site/: the data adapter, the hiding rules, the start page
# the navigation bar: the app's Shops tab is only New releases here, so it is called News and lives at /news (Marco, 2026-12-24)
SHELL = [('name: "Shops", href: "/tracker"', 'name: "News", href: "/news"'),
         ('if (under("/tracker") ||', 'if (under("/news") || under("/tracker") ||')]
NOINDEX = '<meta name="robots" content="noindex,nofollow">\n'
CSS = '<link rel="stylesheet" href="/ui/readonly.css">\n'
ADAPTER = '<script src="/ui/readonly.js"></script>\n'


class PageError(Exception):
    pass


# The three pages. src: the app's file; out: the page (its address is /<out> without .html, the same as in the app); js: its script;
# controls: the saved list of controls (viewer/site/); blocks: how many inline scripts the app's file has; html, script: the changes.
SHELVES = {
    "name": "Shelves", "src": "shelves.html", "out": "shelves.html", "js": "ui/shelves.js", "controls": "controls.txt", "blocks": 1,
    "html": [
        ('<body class="sc-base">', '<body class="sc-base shared">'),              # the page shows its app-only parts without this class
        ('<link rel="stylesheet" href="/ui/sound.css">', NOINDEX + '<link rel="stylesheet" href="/ui/sound.css">\n' + CSS.strip()),
        ('<script src="/ui/shelf-bandcamp.js"></script>\n', ''),                  # the cart helper: not shared
        ('<script src="/ui/shelf-digital.js"></script>\n', ADAPTER),
        ('<script src="/ui/shelf-digital-ui.js"></script>', ''),                  # the Rekordbox column: not shared
    ],
    "script": [
        # covers are plain files, and only asked for when there is one
        ('<img loading="lazy" alt="" src="/shelves/art?id=${r.id}" onerror="this.remove()">',
         '${r.cover ? `<img loading="lazy" alt="" src="/covers/${r.id}.jpg">` : ""}'),
        # not shared: BPM source, the Rekordbox column
        ('["source", "BPM source", 1], ', ''),
        ('["source", "Source"], ["digital", "Digital"], ', ''),
        ('["added", "Date added"], ["digital", "Digital"], ["cube", "Crate"]];\nconst TCOLS', '["added", "Date added"], ["cube", "Crate"]];\nconst TCOLS'),
    ],
}
COLLECTION = {
    "name": "Collection", "src": "app.html", "out": "collection.html", "js": "ui/collection.js", "controls": "controls-collection.txt", "blocks": 1,
    "html": [
        ('<link rel="preconnect" href="https://fonts.googleapis.com">\n', NOINDEX),      # nothing is loaded from Google: the fonts fall back like on Shelves
        ('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', ''),
        ('<link href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@400;500;600&family=Fira+Sans+Condensed:wght@500;600;700&display=swap" rel="stylesheet">\n', ''),
        ('</head>\n<body>', CSS + '</head>\n<body class="shared">'),
        ('<script src="/ui/tap.js"></script>\n', ADAPTER),                        # tapping a BPM is editing
    ],
    "script": [
        ('<img src="/shelves/art?id=${esc(r.id)}" alt="" width="38" height="38" loading="lazy" decoding="async">',
         '${r.cover ? `<img src="/covers/${esc(r.id)}.jpg" alt="" width="38" height="38" loading="lazy" decoding="async">` : ""}'),
        ('<p class="muted">Your Discogs collection. Click a record to hear it and add it to the print queue; click a heading to sort.</p>',
         '<p class="muted">Click a record to hear it; click a heading to sort.</p>'),
        # not shared: whether a label was printed
        ('["status", "Label status", ""], ', ''),
        ('<td>${statusPill(r)}</td><td class="hide-sm">', '<td class="hide-sm">'),
        # only the Collection view exists here, and the ticks are only "what is playing": nothing is remembered as a print queue
        ('const h = location.hash.slice(1);\n  if (h === "make-labels" && S.make)', 'const h = "collection";\n  if (h === "make-labels" && S.make)'),
        ('  loadQueue();\n  if (p === "/make"', '  if (p === "/make"'),
    ],
}
TRACKER = {
    "name": "New releases", "src": "tracker/tracker.html", "out": "news.html", "js": "ui/tracker/tracker.js", "controls": "controls-tracker.txt", "blocks": 2,
    "html": [
        ('<link rel="stylesheet" href="/ui/sound.css">', NOINDEX + '<link rel="stylesheet" href="/ui/sound.css">'),
        ('</head>\n<body>', CSS + '</head>\n<body class="shared">'),
        # settings, first run and mail: not shared (readonly.js has empty stand-ins)
        ('<script src="/ui/tracker/api.js"></script>\n', ADAPTER),
        ('<script src="/ui/tracker/setup-card.js"></script>\n', ''),
        ('<script src="/ui/tracker/first-run.js"></script>\n', ''),
        ('<script src="/ui/tracker/sync-view.js"></script>\n', ''),
        ('<script src="/ui/tracker/backfill-view.js"></script>\n', ''),
        ('<title>New releases ·', '<title>News ·'),
        ('id="vInbox" href="/tracker"', 'id="vInbox" href="/news"'),
        (' · O order (asks again when Order sends the mail) · W wishlist · S skip · U undo', ''),
        ('One-key shortcuts (J, K, O, W, S, U, Space, arrows…)', 'One-key shortcuts (J, K, Space, arrows…)'),
    ],
    "script": [
        ("history.pushState(null, '', '/tracker');", "history.pushState(null, '', '/news');"),
        ("function act(i, a) {\n", "function act(i, a) {\n  return;                                        // read-only: no order, wishlist or skip\n"),
        ("""+ ' to listen · ' + inTime.filter(c => c.status === 'wishlist').length + ' in wishlist';""", """+ ' to listen';"""),
        ("'Nothing here. Sync runs every 30 minutes.'", "'Nothing here.'"),
        ("if (location.hash === '#orders') setMode('tracker');", ""),              # Orders is not shared
        ("const m = location.hash === '#orders' ? 'tracker' : 'inbox'; if (m !== mode) setMode(m); });\nwindow.", "});\nwindow."),
        ("window.addEventListener('hashchange', () => { const m = location.hash === '#orders' ? 'tracker' : 'inbox'; if (m !== mode) setMode(m); });\n", ""),
    ],
}
PAGES = [COLLECTION, SHELVES, TRACKER]
OUTPUT = [x for p in PAGES for x in (p["out"], p["js"])] + ["ui/" + f for f in AS_IS + OURS + ["shell.js"]] + ["home.html"] + getpage.FILES   # everything that goes online besides data/ and covers/


def swap(text, changes, name):
    for old, new in changes:
        n = text.count(old)
        if n != 1:
            raise PageError("labClaudio's %s page changed: expected this once, found it %d times: %s" % (name, n, old[:90]))
        text = text.replace(old, new)
    return text


def make(source, page=SHELVES):
    """The app's page -> (page, script). Inline scripts become one file, so the site can forbid inline scripts."""
    html = swap(source, page["html"], page["name"])
    blocks = re.findall(r"<script>\n(.*?)</script>", html, re.S)
    if len(blocks) != page["blocks"]:
        raise PageError("labClaudio's %s page changed: expected %d inline script(s), found %d" % (page["name"], page["blocks"], len(blocks)))
    for b in blocks[:-1]:
        html = html.replace("<script>\n" + b + "</script>", "")
    html = html.replace("<script>\n" + blocks[-1] + "</script>", '<script src="/%s"></script>' % page["js"])
    script = swap("\n".join(blocks), page["script"], page["name"])
    if re.search(r"<script(?![^>]*\ssrc=)", html) or re.search(r"\son[a-z]+=[\"']", html + script):
        raise PageError("labClaudio's %s page has an inline script or handler that the shared site would block." % page["name"])
    return html, script


def controls(source):
    """Every id, data- name and script file in the app's page: a new button or a renamed one changes this list."""
    return sorted(set(re.findall(r"""\bid=["'][\w-]+|\bdata-[a-z]+|<script[^>]*\bsrc=["'][^"']+""", source)))


def check_controls(source, saved, name="Shelves"):
    now, known = set(controls(source)), set(saved.split("\n")) - {""}
    if now != known:
        raise PageError("labClaudio's %s page has different controls. New: %s. Gone: %s. Check that nothing new edits data, update "
                        "readonly.css if needed, then save the list with: python3 viewer/page.py --save-controls"
                        % (name, ", ".join(sorted(now - known)) or "none", ", ".join(sorted(known - now)) or "none"))


def build(ui, ours, dst):
    """Write exactly OUTPUT into the new folder dst."""
    for f in [ui / p["src"] for p in PAGES] + [ui / n for n in AS_IS + ["shell.js"]] + [ours / n for n in OURS + ["home.html"] + [p["controls"] for p in PAGES]]:
        if f.is_symlink() or not f.is_file():
            raise PageError("%s is missing or is a link." % f)
    done = []
    for p in PAGES:
        source = (ui / p["src"]).read_text(encoding="utf-8")
        html, script = make(source, p)
        check_controls(source, (ours / p["controls"]).read_text(encoding="utf-8"), p["name"])
        done += [(p["out"], html), (p["js"], script)]
    done.append(("ui/shell.js", swap((ui / "shell.js").read_text(encoding="utf-8"), SHELL, "navigation")))
    (dst / "ui/tracker").mkdir(parents=True)
    for name, text in done:
        (dst / name).write_text(text, encoding="utf-8")
    for src, names in ((ui, AS_IS), (ours, OURS)):
        for n in names:
            shutil.copyfile(src / n, dst / "ui" / n)
    shutil.copyfile(ours / "home.html", dst / "home.html")
    try:
        getpage.write(dst, ui)
    except getpage.BuildError as e:
        raise PageError("The page /get: %s" % e)


if __name__ == "__main__":
    if sys.argv[1:] != ["--save-controls"]:
        sys.exit("Usage: python3 viewer/page.py --save-controls")
    for p in PAGES:
        (HERE / "site" / p["controls"]).write_text("\n".join(controls((UI / p["src"]).read_text(encoding="utf-8"))) + "\n", encoding="utf-8")
        print("Saved viewer/site/" + p["controls"])
