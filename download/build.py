#!/usr/bin/env python3
"""Build download/dist/, the public download page: page.html + README.md + the app's own look. Standard library only.

  python3 download/build.py        (wrangler runs this by itself before every deploy, so the page always has the README of that moment)

The converter knows only the Markdown our README uses. Anything else stops the build, so a half-converted page never goes online.
"""
import html, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUB = HERE.parent
UI = HUB / "labClaudio/arrivals/ui"
LOOK = ["sound.css", "nav.css", "logo.svg"]
REPO = "https://github.com/mrc107/soundClaudio/blob/main/"


class BuildError(Exception):
    pass


def slug(heading):
    """The same anchor GitHub makes for a heading, so the links inside the README work here too."""
    return re.sub(r"[^\w\- ]", "", re.sub(r"[`*]", "", heading).strip().lower()).replace(" ", "-")


def inline(text):
    keep = []
    def stash(s):
        keep.append(s); return "\x00%d\x00" % (len(keep) - 1)
    def link(m):
        label, to = m.group(1), m.group(2)
        if to.startswith("#"):
            return stash('<a href="%s">' % html.escape(to)) + label + stash("</a>")
        if "://" not in to:
            to = REPO + to                                       # a file of this repo
        if not to.startswith("https://"):
            raise BuildError("Link that is not https: " + to)
        return stash('<a href="%s" rel="noopener">' % html.escape(to)) + label + stash("</a>")
    text = re.sub(r"`([^`]+)`", lambda m: stash("<code>%s</code>" % html.escape(m.group(1))), text)
    text = re.sub(r"<(https://[^>\s]+)>", lambda m: stash('<a href="%s" rel="noopener">%s</a>' % ((html.escape(m.group(1)),) * 2)), text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*\s][^*]*?)\*", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], text)


def convert(md):
    """Headings, paragraphs, one-level lists, tables and rules. Returns HTML."""
    out, lines, i = [], md.split("\n"), 0
    item = re.compile(r"(- |\d+\. )(.*)")
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
        elif ln.strip() == "---":
            out.append("<hr>"); i += 1
        elif (m := re.match(r"(#{1,4}) (.+)", ln)):
            n = len(m.group(1)); out.append('<h%d id="%s">%s</h%d>' % (n, slug(m.group(2)), inline(m.group(2)), n)); i += 1
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            if len(rows) < 2 or not all(re.fullmatch(r":?-+:?", c) for c in rows[1]) or len({len(r) for r in rows}) != 1:
                raise BuildError("A table I cannot read near: " + ln[:80])
            head = "".join("<th>%s</th>" % inline(c) for c in rows[0])
            body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows[2:])
            out.append('<div class="tablewrap"><table class="sc-table"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (head, body))
        elif (m := item.match(ln)):
            tag, items = "ul" if m.group(1) == "- " else "ol", []
            while i < len(lines) and (m := item.match(lines[i])) and (m.group(1) == "- ") == (tag == "ul"):
                items.append("<li>%s</li>" % inline(m.group(2))); i += 1
            out.append("<%s>%s</%s>" % (tag, "".join(items), tag))
        elif re.match(r"\s|[>*+<!]|```|~~~|=+$", ln) and not ln.startswith("**"):
            raise BuildError("Markdown this page cannot show, line %d: %s" % (i + 1, ln[:80]))
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r"#{1,4} |\||---$|- |\d+\. ", lines[i]):
                para.append(lines[i]); i += 1
            out.append("<p>%s</p>" % inline(" ".join(para)))
    return "\n".join(out)


def check_anchors(page):
    ids = re.findall(r'\bid="([^"]+)"', page)
    twice = {x for x in ids if ids.count(x) > 1}
    lost = {a for a in re.findall(r'href="#([^"]+)"', page) if a not in ids}
    if twice or lost:
        raise BuildError("Anchors used twice: %s. Links to nothing: %s" % (sorted(twice), sorted(lost)))


def page(template, readme):
    body = readme.split("\n", 1)
    if body[0] != "# soundClaudio":
        raise BuildError("README.md does not start with '# soundClaudio'")
    if template.count("<!--README-->") != 1:
        raise BuildError("page.html needs <!--README--> once")
    done = template.replace("<!--README-->", convert(body[1]))
    check_anchors(done)
    if re.search(r"<script(?![^>]*\ssrc=)|\son[a-z]+=", done):
        raise BuildError("An inline script would be blocked on the site")
    return done


def build(dst=HERE / "dist"):
    made = page((HERE / "page.html").read_text(encoding="utf-8"), (HUB / "README.md").read_text(encoding="utf-8"))
    new = dst.with_name(dst.name + ".new")
    shutil.rmtree(new, ignore_errors=True)                       # only our own half-made folder
    (new / "ui").mkdir(parents=True)
    (new / "index.html").write_text(made, encoding="utf-8")
    for n in ("download.js", "download.css", "_headers"):
        shutil.copyfile(HERE / n, new / n)
    for n in LOOK:
        shutil.copyfile(UI / n, new / "ui" / n)
    old = dst.with_name(dst.name + ".previous")
    if dst.exists():
        shutil.rmtree(old, ignore_errors=True)
        dst.rename(old)
    new.rename(dst)


if __name__ == "__main__":
    try:
        build()
    except (BuildError, OSError) as e:
        sys.exit("STOPPED: %s" % e)
    print("Built download/dist")
