# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools[woff]>=4.60", "freetype-py>=2.5"]
# ///
"""Run with `uv run tests/test_six.py` from the repository root."""
import importlib.util
from pathlib import Path
import unittest
import freetype
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fix_six", ROOT / "scripts/fix-six.py")
patch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(patch)


class SixRegression(unittest.TestCase):
    def test_terminal_fits_cap_height_and_fix_is_idempotent(self):
        files = list((ROOT / "fonts").rglob("*.ttf")) + list((ROOT / "fonts").rglob("*.woff2"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(font=path.name), TTFont(path) as font:
                glyph = font["glyf"][font.getBestCmap()[ord("6")]]
                self.assertEqual(glyph.yMax, font["OS/2"].sCapHeight)
                self.assertFalse(patch.fix_six(font))

    def test_freetype_regular_raster_rows(self):
        # 9 pt at 96 dpi is 12 px; the reported extra row also occurs at 18 px.
        for family in (ROOT / "fonts").iterdir():
            path = family / "ttf" / f"{family.name}-Regular.ttf"
            if not path.exists():
                continue
            face = freetype.Face(str(path))
            for size in (12, 18):
                with self.subTest(font=path.name, pixels=size):
                    face.set_pixel_sizes(0, size)
                    tops = {}
                    for char in "02689":
                        face.load_char(char, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_FORCE_AUTOHINT)
                        tops[char] = face.glyph.bitmap_top
                    self.assertEqual(tops["6"], tops["0"])
                    self.assertEqual(tops["6"], tops["8"])


if __name__ == "__main__":
    unittest.main()
