import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import getpage as B


class Convert(unittest.TestCase):
    def test_what_the_readme_uses(self):
        h = B.convert("## Update, repair\n\nA **b** and *c* `x<y>`\nnext\n\n- one\n- [two](docs/A.md)\n\n1. go <https://a.example/x>\n\n---\n\n| A | B |\n|---|---|\n| [q](#update-repair) | 2 |")
        for want in ('<h2 id="update-repair">', "<strong>b</strong>", "<em>c</em>", "<code>x&lt;y&gt;</code> next</p>", "<ul><li>one</li>",
                     'href="https://github.com/mrc107/soundClaudio/blob/main/docs/A.md"', '<ol><li>go <a href="https://a.example/x"', "<hr>", '<td><a href="#update-repair">q</a></td>'):
            self.assertIn(want, h)

    def test_refuses_what_it_cannot_show(self):
        for bad in ("```sh\nrm\n```", "> quote", "<img src=x onerror=1>", "- a\n  - nested", "| a | b |\n|---|---|\n| 1 |", "[x](http://a.example)", "[x](javascript://y)", "![a](https://a.example/b.png)"):
            with self.assertRaises(B.BuildError, msg=bad): B.convert(bad)

    def test_html_in_text_is_only_text(self):
        self.assertIn("a &lt;script&gt; b", B.convert("a <script> b"))


class Page(unittest.TestCase):
    def test_real_readme(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / "dist"; B.write(d); h = (d / "get.html").read_text()
            self.assertEqual(sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file()),
                             sorted(B.FILES))
            for f in ("get.html", "get/ui/sound.css", "get/ui/nav.css", "get/download.css"):      # without a login only /get... can be loaded
                for a in __import__("re").findall(r"""(?:src="|<link[^>]*href="|<use href="|url\(["']?)(/[^"')#]+)""", (d / f).read_text()):
                    self.assertIn(a.lstrip("/"), B.FILES, f)
            self.assertIn('id="install-the-mac-app"', h); self.assertNotIn("**", h); self.assertNotIn("](", h)

    def test_broken_anchor_stops(self):
        with self.assertRaises(B.BuildError): B.page("<!--README-->", "# soundClaudio\n[x](#nowhere)")


if __name__ == "__main__":
    unittest.main()
