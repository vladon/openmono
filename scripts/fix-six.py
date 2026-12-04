# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools[woff]>=4.60"]
# ///
"""Remove the pointed six terminal's overshoot without changing its spacing."""
import argparse
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable


def fix_six(font):
    glyph = font["glyf"]["six"]
    cap_height = font["OS/2"].sCapHeight
    changed = False
    # The pointed overshoot gains an extra raster row under FreeType autohinting.
    for index, (x, y) in enumerate(glyph.coordinates):
        if y > cap_height:
            glyph.coordinates[index] = (x, cap_height)
            changed = True
    if changed:
        glyph.recalcBounds(font["glyf"])
    return changed


def patch_file(path):
    with TTFont(path, recalcBBoxes=False, recalcTimestamp=False) as font:
        cmap = font.reader["cmap"]
        if not fix_six(font):
            return False
        # Glyph-name inference loads cmap; keep its original binary encoding.
        font["cmap"] = DefaultTable("cmap")
        font["cmap"].data = cmap
        font.save(path)
        return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="TTF/WOFF2 files or directories (updated in place)")
    args = parser.parse_args()
    files = sorted({file for path in args.paths for file in
                    (path.rglob("*") if path.is_dir() else [path])
                    if file.suffix.lower() in {".ttf", ".woff2"}})
    if not files:
        parser.error("no TTF or WOFF2 files found")
    changed = 0
    for path in files:
        changed += patch_file(path)
    print(f"Updated {changed} of {len(files)} fonts")


if __name__ == "__main__":
    main()
