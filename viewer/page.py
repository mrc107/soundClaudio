#!/usr/bin/env python3
"""Make the shared page from labClaudio's own Shelves page (arrivals/ui/shelves.html), without the edit controls.

The page is never copied by hand: every export starts again from the app's files, so the shared site follows the app.
Each change below must match exactly once. If the app's page changes so that one no longer fits, the export stops and says which.
"""
import re, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
UI = HERE.parent / "labClaudio/arrivals/ui"
AS_IS = ["sound.css", "nav.css", "shell.js", "logo.svg", "shelf-filter.js"]      # copied from the app (only SHELL below is changed)
OURS = ["readonly.js", "readonly.css"]                                           # viewer/site/: the data adapter and the hiding rules
OUTPUT = ["index.html", "ui/shelves.js"] + ["ui/" + f for f in AS_IS + OURS]     # everything that goes online besides data/ and covers/


class PageError(Exception):
    pass


SHELL = [('name: "Shelves", href: "/shelves"', 'name: "Shelves", href: "/"')]              # the shared page lives at /

HTML = [
    ('<body class="sc-base">', '<body class="sc-base shared">'),                  # the page shows its app-only parts without this class
    ('<link rel="stylesheet" href="/ui/sound.css">',
     '<meta name="robots" content="noindex,nofollow">\n<link rel="stylesheet" href="/ui/sound.css">\n<link rel="stylesheet" href="/ui/readonly.css">'),
    ('<script src="/ui/shelf-bandcamp.js"></script>\n', ''),                      # the cart helper: not shared
    ('<script src="/ui/shelf-digital.js"></script>\n', '<script src="/ui/readonly.js"></script>\n'),
    ('<script src="/ui/shelf-digital-ui.js"></script>', ''),                      # the Rekordbox column: not shared
]
SCRIPT = [
    # covers are plain files, and only asked for when there is one
    ('<img loading="lazy" alt="" src="/shelves/art?id=${r.id}" onerror="this.remove()">',
     '${r.cover ? `<img loading="lazy" alt="" src="/covers/${r.id}.jpg">` : ""}'),
    # not shared: BPM source, the Rekordbox column
    ('["source", "BPM source", 1], ', ''),
    ('["source", "Source"], ["digital", "Digital"], ', ''),
    ('["added", "Date added"], ["digital", "Digital"], ["cube", "Crate"]];\nconst TCOLS', '["added", "Date added"], ["cube", "Crate"]];\nconst TCOLS'),
]


def swap(text, changes, name):
    for old, new in changes:
        n = text.count(old)
        if n != 1:
            raise PageError("labClaudio's Shelves page changed: expected this once in %s, found it %d times: %s" % (name, n, old[:90]))
        text = text.replace(old, new)
    return text


def make(source):
    """shelves.html text -> (index.html, shelves.js). The inline script becomes a file, so the site can forbid inline scripts."""
    html = swap(source, HTML, "the page")
    blocks = re.findall(r"<script>\n(.*?)</script>", html, re.S)
    if len(blocks) != 1:
        raise PageError("labClaudio's Shelves page changed: expected one inline script, found %d" % len(blocks))
    html = html.replace("<script>\n" + blocks[0] + "</script>", '<script src="/ui/shelves.js"></script>')
    script = swap(blocks[0], SCRIPT, "the script")
    if re.search(r"<script(?![^>]*\ssrc=)", html) or re.search(r"\son[a-z]+=[\"']", html + script):
        raise PageError("labClaudio's Shelves page has an inline script or handler that the shared site would block.")
    return html, script


def controls(source):
    """Every id, data- name and script file in the app's page: a new button or a renamed one changes this list."""
    return sorted(set(re.findall(r"""\bid=["'][\w-]+|\bdata-[a-z]+|<script[^>]*\bsrc=["'][^"']+""", source)))


def check_controls(source, saved):
    now, known = set(controls(source)), set(saved.split("\n")) - {""}
    if now != known:
        raise PageError("labClaudio's Shelves page has different controls. New: %s. Gone: %s. Check that nothing new edits data, update "
                        "readonly.css if needed, then save the list with: python3 viewer/page.py --save-controls"
                        % (", ".join(sorted(now - known)) or "none", ", ".join(sorted(known - now)) or "none"))


def build(ui, ours, dst):
    """Write exactly OUTPUT into the new folder dst."""
    for f in [ui / "shelves.html"] + [ui / n for n in AS_IS] + [ours / n for n in OURS + ["controls.txt"]]:
        if f.is_symlink() or not f.is_file():
            raise PageError("%s is missing or is a link." % f)
    source = (ui / "shelves.html").read_text(encoding="utf-8")
    html, script = make(source)
    check_controls(source, (ours / "controls.txt").read_text(encoding="utf-8"))
    shell = swap((ui / "shell.js").read_text(encoding="utf-8"), SHELL, "shell.js")
    (dst / "ui").mkdir(parents=True)
    (dst / "index.html").write_text(html, encoding="utf-8")
    (dst / "ui/shelves.js").write_text(script, encoding="utf-8")
    for n in AS_IS:
        shutil.copyfile(ui / n, dst / "ui" / n)
    (dst / "ui/shell.js").write_text(shell, encoding="utf-8")
    for n in OURS:
        shutil.copyfile(ours / n, dst / "ui" / n)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] != ["--save-controls"]:
        sys.exit("Usage: python3 viewer/page.py --save-controls")
    (HERE / "site/controls.txt").write_text("\n".join(controls((UI / "shelves.html").read_text(encoding="utf-8"))) + "\n", encoding="utf-8")
    print("Saved viewer/site/controls.txt")
