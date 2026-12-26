"""The default cover folder follows labClaudio's data setting (LABCLAUDIO_DATA, then [paths] data)."""
import os, shutil, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export

REAL_LAB = Path(__file__).resolve().parents[2] / "labClaudio"


class DefaultArtCache(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.lab = self.tmp / "labClaudio"
        self.lab.mkdir()
        for name in ("labclaudio_config.py", "venvs.py"):
            shutil.copy(REAL_LAB / name, self.lab / name)
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("LABCLAUDIO_DATA", None)

    def toml(self, text):
        (self.lab / "labclaudio.toml").write_text(text, encoding="utf-8")

    def test_follows_the_paths_data_setting(self):
        self.toml('[paths]\ndata = "%s"\n' % (self.tmp / "moved data"))
        self.assertEqual(export.default_art_cache(self.lab), self.tmp / "moved data/arrivals/art_cache")

    def test_environment_wins(self):
        self.toml('[paths]\ndata = "%s"\n' % (self.tmp / "moved"))
        os.environ["LABCLAUDIO_DATA"] = str(self.tmp / "env")
        self.assertEqual(export.default_art_cache(self.lab), self.tmp / "env/arrivals/art_cache")

    def test_without_the_setting_it_is_the_program_folder(self):
        self.toml("[paths]\n")
        self.assertEqual(export.default_art_cache(self.lab).resolve(), (self.lab / "arrivals/art_cache").resolve())

    def test_without_the_app_config_module_it_is_the_program_folder(self):
        self.assertEqual(export.default_art_cache(self.tmp / "none"), self.tmp / "none/arrivals/art_cache")


if __name__ == "__main__":
    unittest.main()
