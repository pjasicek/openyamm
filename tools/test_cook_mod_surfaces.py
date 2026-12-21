import tempfile
import unittest
from pathlib import Path

from PIL import Image

import cook_mod


class ModSurfaceCookTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        folder = Path(scratch.name) / "mods/lantern"
        folder.mkdir(parents=True)
        (folder / "mod.yml").write_text("format: 2\nid: lantern\n")
        self.mod = cook_mod.Mod(folder)
        self.master = self.mod.assets / "textures_x4/lant_wall.png"
        self.master.parent.mkdir(parents=True)
        Image.new("RGB", (64, 32), "grey").save(self.master)

    def test_only_x4_masters_with_a_full_mobile_block(self):
        self.assertTrue(cook_mod.verify(self.mod)[0])
        Image.new("RGB", (64, 4)).save(self.master)
        with self.assertRaisesRegex(SystemExit, "powers of two"):
            cook_mod.surface_masters(self.mod)
        misplaced = self.mod.assets / "textures_x2/lant_wall.png"
        misplaced.parent.mkdir()
        self.master.rename(misplaced)
        with self.assertRaisesRegex(SystemExit, "textures_x4"):
            cook_mod.surface_masters(self.mod)

    @unittest.skipUnless(cook_mod.DEFAULT_COOKER.is_file(), "build openyamm_model_texture_cook first")
    def test_cook_pair_repair_and_release(self):
        def cook():
            cook_mod.cook_pictures(self.mod, cook_mod.DEFAULT_COOKER, False, surfaces=True)
            self.assertEqual(cook_mod.verify(self.mod)[0], [])

        cook()
        desktop = self.master.with_suffix(".oytex")
        mobile = self.mod.android / "textures_x2/lant_wall.oytex"
        for path, codec, width, height, levels in ((desktop, 1, 64, 32, 7), (mobile, 9, 32, 16, 6)):
            header = cook_mod.header(path)
            self.assertEqual((header["codec"], header["width"], header["height"], header["levels"]),
                             (codec, width, height, levels))
        stamp = desktop.stat().st_mtime_ns
        mobile.unlink()
        self.assertTrue(cook_mod.verify(self.mod)[0])
        cook()
        self.assertEqual(desktop.stat().st_mtime_ns, stamp)
        Image.new("RGB", (64, 32), "blue").save(self.master)
        self.assertTrue(cook_mod.verify(self.mod)[0])
        cook()
        self.master.unlink()
        self.assertEqual(cook_mod.verify(self.mod)[0], [])  # A release has just the cooked pair.
        cook()
        self.assertFalse(desktop.exists())
        self.assertFalse(mobile.exists())


if __name__ == "__main__":
    unittest.main()
