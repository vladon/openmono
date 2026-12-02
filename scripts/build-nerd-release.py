# /// script
# requires-python = ">=3.11"
# dependencies = ["fonttools==4.69.1", "brotli==1.2.0"]
# ///
"""Build and check OpenMono Nerd release ZIPs from the pinned v1.001 fonts.

Install FontForge with Python scripting support, curl and uv, then run:

    uv run scripts/build-nerd-release.py --output dist

Use --fontforge to select a FontForge executable outside PATH.
"""
import argparse
import hashlib
import shutil
import subprocess
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import partial
from copy import deepcopy
from pathlib import Path

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.DefaultTable import DefaultTable

RELEASES = {
    "OpenMonoKinky-1.001.zip": (
        "https://github.com/anomalyco/openmono/releases/download/v1.001/OpenMonoKinky-1.001.zip",
        "b054472f69770da0dc687c1cf8f7cffefff57025dc11235cfee365725578a796",
    ),
    "OpenMonoNerd-1.001.zip": (
        "https://github.com/anomalyco/openmono/releases/download/v1.001/OpenMonoNerd-1.001.zip",
        "1ce41fc09ec180244ecc1c15d01da2b755fe49128c47964b8a23e7631dc0e667",
    ),
    "OpenMono-1.001.zip": (
        "https://github.com/anomalyco/openmono/releases/download/v1.001/OpenMono-1.001.zip",
        "9432b508cb1e7a839262616e6967c58cdafcf18d1ef6dba46d11ac3695637477",
    ),
    "patcher.zip": (
        "https://github.com/ryanoasis/nerd-fonts/releases/download/v3.5.1/FontPatcher.zip",
        "42bcb32145499a35732274c7fc48deb434ad0d2e0e118f98527c1479c6fa251a",
    ),
}
FAMILIES = {
    "OpenMono": ("OpenMonoNerd", "OpenMono Nerd", "OpenMono"),
    "OpenMonoKinky": ("OpenMonoKinkyNerd", "OpenMono Kinky Nerd", "OpenMono Kinky"),
}
WIDTHS = {"": 600, "SemiCondensed": 562, "Condensed": 525,
          "ExtraCondensed": 488, "UltraCondensed": 450}
WEIGHTS = ("Thin", "ExtraLight", "Light", "", "Medium", "SemiBold", "Bold", "ExtraBold", "Black")
EXISTING = ("Regular", "Italic", "Bold", "BoldItalic")
DONOR_STYLES = ('Regular', 'SemiCondensed', 'Condensed', 'ExtraCondensed', 'UltraCondensed')

SHIPPED_ICONS = {
    0xE0B0, 0xE0B2, 0xE0B4, 0xE0B6, 0xE0C0, 0xE0C2, 0xE0C8, 0xE0CA,
    0xE0CC, 0xE0D2, 0xE0D4, 0xE0D6, 0xE0D7, *range(0xEE00, 0xEE06), 0xF089,
}
SHIPPED_POWER_SYMBOLS = {0x23FB, 0x23FC, 0x23FD, 0x23FE, 0x2B58}
SAMPLES = {0xE0B0, 0xF09B, 0xF0004, 0xEA60, 0xF303}
VERTICAL = {
    "hhea": ("ascent", "descent", "lineGap", "caretSlopeRise", "caretSlopeRun", "caretOffset"),
    "OS/2": ("sTypoAscender", "sTypoDescender", "sTypoLineGap", "usWinAscent",
             "usWinDescent", "fsSelection", "usWeightClass", "usWidthClass",
             "sxHeight", "sCapHeight", "xAvgCharWidth"),
    "head": ("unitsPerEm", "macStyle"),
    "post": ("isFixedPitch", "italicAngle", "underlinePosition", "underlineThickness"),
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unpack(work):
    for name, (url, digest) in RELEASES.items():
        path = work / name
        if not path.exists():
            subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error",
                            url, "--output", str(path)], check=True)
        with path.open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == digest,
                    f"Unexpected SHA256 for {path}")
        with zipfile.ZipFile(path) as archive:
            archive.extractall(work)

def scaled_outline(source, name, x_scale, y_scale, x_offset=0):
    pen = TTGlyphPen(source.getGlyphSet())
    source.getGlyphSet()[name].draw(TransformPen(pen, (x_scale, 0, 0, y_scale, x_offset, 0)))
    glyph = pen.glyph()
    require(not glyph.isComposite(), f"Unexpected composite outline: {name}")
    glyph.recalcBounds(source["glyf"])
    return glyph, glyph.xMin


def terminal_mappings(font, official, base_map, cell, order):
    gsub = font["GSUB"].table
    indices = next(record.Feature.LookupListIndex for record in gsub.FeatureList.FeatureRecord
                   if record.FeatureTag == "NWID")
    narrow = {
        old: new
        for index in indices
        for subtable in gsub.LookupList.Lookup[index].SubTable
        for old, new in subtable.mapping.items()
    }
    shipped = official.getBestCmap()
    mappings = {}
    for cp, old in base_map.items():
        advance = font["hmtx"][old][0]
        if advance <= cell:
            continue
        alternate = narrow.get(old)
        if alternate is not None and cp not in SHIPPED_POWER_SYMBOLS:
            require(font["hmtx"][alternate][0] == cell, f"Invalid NWID advance U+{cp:X}")
            mappings[cp] = alternate
            continue
        source, name = (official, shipped[cp]) if cp in shipped else (font, old)
        scale = cell / source["hmtx"][name][0]
        glyph, bearing = scaled_outline(source, name, scale, 1)
        name = f"terminal{cp:06X}"
        order.append(name)
        font["glyf"][name] = glyph
        font["hmtx"][name] = (cell, bearing)
        mappings[cp] = name
    return mappings


def merge(original, donor, official, destination, family):
    with TTFont(original, recalcBBoxes=True, recalcTimestamp=False) as font, TTFont(donor) as icons:
        original_gsub = font.getTableData("GSUB")
        base_map = font.getBestCmap().copy()
        donor_map = icons.getBestCmap()
        codepoints = sorted(donor_map.keys() - base_map.keys())
        require(len(codepoints) == 10862 and SAMPLES <= set(codepoints),
                f"{donor.name}: incomplete Nerd glyph coverage ({len(codepoints)})")
        require(font["head"].unitsPerEm == icons["head"].unitsPerEm, "Donor UPM differs")
        cell = font["hmtx"][base_map[0x30]][0]
        additions = {}
        order = font.getGlyphOrder()[:]
        for cp in codepoints:
            donor_name = donor_map[cp]
            glyph = deepcopy(icons["glyf"][donor_name])
            require(glyph.numberOfContours > 0 or cp in {0x2800, 0xEC03}, f"Unexpected empty or composite icon U+{cp:X}")
            width, bearing = icons["hmtx"][donor_name]
            require(width == cell, f"U+{cp:X}: expected one cell ({cell}), got {width}")
            name = f"nerd{cp:06X}"
            additions[cp] = name
            order.append(name)
            font["glyf"][name] = glyph
            font["hmtx"][name] = (width, bearing)
        with TTFont(official) as extras:
            official_map = extras.getBestCmap()
            terminal = terminal_mappings(font, extras, base_map, cell, order)
            for cp in SHIPPED_ICONS:
                require(cp in additions, f"Missing expected patcher icon U+{cp:X}")
                source_name = official_map[cp]
                scale = cell / extras["hmtx"][source_name][0]
                glyph, bearing = scaled_outline(extras, source_name, scale, 1)
                name = additions[cp]
                font["glyf"][name] = glyph
                font["hmtx"][name] = (cell, bearing)
            extra_points = sorted(official_map.keys() - base_map.keys() - additions.keys())
            require(len(extra_points) == 43, f"Unexpected supplemental coverage: {official.name}")
            require(extras["head"].unitsPerEm == font["head"].unitsPerEm, "Official font UPM differs")
            for cp in extra_points:
                source_name = official_map[cp]
                width, bearing = extras["hmtx"][source_name]
                glyph = deepcopy(extras["glyf"][source_name])
                require(width == 600 and glyph.numberOfContours > 0,
                        f"Unexpected official icon metrics: U+{cp:X}")
                if cell != width:
                    scale = cell / width
                    # Legacy computing tiles must retain their full height.
                    is_tile = cp >= 0x1CD00
                    glyph, bearing = scaled_outline(extras, source_name, scale,
                                                      1 if is_tile else scale)
                name = f"nerd{cp:06X}"
                additions[cp] = name
                order.append(name)
                font["glyf"][name] = glyph
                font["hmtx"][name] = (cell, bearing)
        font.setGlyphOrder(order)
        for table in font["cmap"].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap.update({cp: name for cp, name in (additions | terminal).items()
                                   if table.format == 12 or cp < 0xFFFF})
        prefix, display_name, base_name = FAMILIES[family]
        for record in font["name"].names:
            value = record.toUnicode()
            if record.nameID in (1, 4, 16, 18, 21):
                value = value.replace(base_name, display_name, 1)
            elif record.nameID in (3, 6, 25):
                value = value.replace(family, prefix, 1)
            elif record.nameID == 5:
                value += "; Nerd Fonts 3.5.1"
            else:
                continue
            record.string = value.encode(record.getEncoding())
        # Only cmap and glyph data change; retain the original GSUB bytes.
        font["GSUB"] = DefaultTable("GSUB")
        font["GSUB"].data = original_gsub
        font.save(destination)
    return sorted(additions)

def glyph_signature(font, name):
    glyph = font['glyf'][name]
    coordinates, endpoints, flags = glyph.getCoordinates(font['glyf'])
    program = getattr(glyph, 'program', None)
    return (tuple(coordinates), tuple(endpoints), bytes(flags),
            bytes(program.getBytecode()) if program is not None else b'')

def verify(original, result, codepoints):
    with TTFont(original) as base, TTFont(result) as final:
        old_map, new_map = base.getBestCmap(), final.getBestCmap()
        require(set(new_map) == set(old_map) | set(codepoints), "Unicode coverage differs")
        require(0x10C0DE in old_map, "Original OpenCode mark missing")
        for key, fields in VERTICAL.items():
            for field in fields:
                require(getattr(base[key], field) == getattr(final[key], field),
                        f"{key}.{field} differs")
        for key in ("GDEF", "GPOS", "GSUB", "gasp"):
            require(base.getTableData(key) == final.getTableData(key), f"{key} differs")
        order, final_order = base.getGlyphOrder(), final.getGlyphOrder()
        for gid, name in enumerate(order):
            require(base["hmtx"][name] == final["hmtx"][final_order[gid]], f"Metrics differ: {name}")
            require(glyph_signature(base, name) == glyph_signature(final, final_order[gid]), f"Outline differs: {name}")
        cell = base["hmtx"][old_map[0x30]][0]
        for old, new in zip(base["cmap"].tables, final["cmap"].tables, strict=True):
            require((old.format, old.platformID, old.platEncID) ==
                    (new.format, new.platformID, new.platEncID), "cmap subtable changed")
            if old.format == 14:
                require(old.uvsDict == new.uvsDict, "Variation selectors differ")
            else:
                require(all(base.getGlyphID(name) == final.getGlyphID(new.cmap[cp])
                            for cp, name in old.cmap.items()
                            if base["hmtx"][name][0] <= cell), "Original single-cell cmap mapping differs")
        require(all(final["hmtx"][name][0] <= cell for name in new_map.values()),
                f"{result.name} contains a double-width encoded glyph")
        require(all(final["hmtx"][new_map[cp]][0] == cell
                    for cp, name in old_map.items() if base["hmtx"][name][0] > cell),
                f"{result.name} has a terminal substitute with an incorrect advance")
        for cp in codepoints:
            name = new_map[cp]
            require(final["hmtx"][name][0] == cell, f"U+{cp:X} is not one cell")
            require(final["glyf"][name].numberOfContours > 0 or cp in {0x2800, 0xEC03}, f"U+{cp:X} is empty")
        return [result.name, len(order), len(old_map), len(codepoints), cell,
                final["name"].getDebugName(6), final["name"].getDebugName(4)]

def patch_donor(original, donor_dir, patcher, fontforge, reuse):
    donor_dir.mkdir(parents=True, exist_ok=True)
    donor = donor_dir / original.name
    if not (reuse and donor.is_file()):
        with (donor_dir / f"{original.stem}.log").open("wb") as log:
            subprocess.run([fontforge, "-script", str(patcher), str(original), "--complete",
                            "--single-width-glyphs", "--careful", "--quiet", "--makegroups", "-1",
                            "--outputdir", str(donor_dir)], stdout=log, stderr=subprocess.STDOUT,
                           check=True)
    return donor

def cell_width(path):
    with TTFont(path) as font:
        return font["hmtx"][font.getBestCmap()[0x30]][0]

def style_matrix():
    return {
        width + weight + slant or "Regular": cell
        for width, cell in WIDTHS.items()
        for weight in WEIGHTS
        for slant in ("", "Italic")
    }


def check_web_font(ttf, woff2):
    with TTFont(ttf) as desktop, TTFont(woff2) as web:
        require(web.flavor == "woff2", f"{woff2.name} is missing WOFF2 encoding")
        require(desktop.getBestCmap() == web.getBestCmap(), f"{woff2.name} coverage differs")
        for tag in ("GDEF", "GPOS", "GSUB", "hmtx", "name"):
            require(desktop.getTableData(tag) == web.getTableData(tag), f"{woff2.name} {tag} differs")


def build_one(original, donors, official_root, stage, family, required_coverage):
    prefix, _, _ = FAMILIES[family]
    style = original.stem.removeprefix(f"{family}-")
    basename = f"{prefix}-{style}"
    ttf, woff2 = stage / "ttf" / f"{basename}.ttf", stage / "woff2" / f"{basename}.woff2"
    cell = cell_width(original)
    require(cell == style_matrix()[style], f"Unexpected cell width for {original.name}")
    if family == "OpenMono" and style in EXISTING:
        # Keep the four released faces byte-for-byte for terminal compatibility.
        for target in (ttf, woff2):
            shutil.copyfile(official_root / target.suffix[1:] / target.name, target)
    else:
        with TTFont(original) as base:
            bold = base["OS/2"].usWeightClass >= 600
            italic = bool(base["head"].macStyle & 2)
        donor_style = ("Bold" if bold else "") + ("Italic" if italic else "") or "Regular"
        official = official_root / "ttf" / f"OpenMonoNerd-{donor_style}.ttf"
        added = merge(original, donors[cell], official, ttf, family)
        verify(original, ttf, added)
        with TTFont(ttf, recalcTimestamp=False) as web:
            web.flavor = "woff2"
            web.save(woff2)
    with TTFont(ttf) as font:
        cmap = font.getBestCmap()
        require(required_coverage <= cmap.keys(), f"{ttf.name} lost shipped Nerd coverage")
        require(all(font["hmtx"][cmap[cp]][0] == cell for cp in SAMPLES),
                f"{ttf.name} has an icon with a non-cell advance")
        postscript = font["name"].getDebugName(6)
    check_web_font(ttf, woff2)
    return postscript


def build_family(family, work, output, official_root, fontforge, jobs, reuse):
    prefix, _, _ = FAMILIES[family]
    source = work / f"{family}-1.001"
    expected = sorted(style_matrix())
    originals = sorted((source / "ttf").glob(f"{family}-*.ttf"))
    require([p.stem.removeprefix(f"{family}-") for p in originals] == expected,
            f"{family} source does not match the 90-style matrix")
    stage = work / "stage" / f"{prefix}-1.001"
    for folder in ("ttf", "woff2"):
        (stage / folder).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=min(jobs, len(DONOR_STYLES))) as pool:
        donor_paths = list(pool.map(lambda style: patch_donor(
            source / "ttf" / f"{family}-{style}.ttf", work / f"{family}-donors",
            work / "font-patcher", fontforge, reuse), DONOR_STYLES))
    donors = {cell_width(path): path for path in donor_paths}
    require(donors.keys() == set(WIDTHS.values()), "Donor widths differ from the release matrix")
    coverage = set()
    for style in EXISTING:
        with TTFont(official_root / "ttf" / f"OpenMonoNerd-{style}.ttf") as font:
            coverage.update(font.getBestCmap())
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        postscript_names = list(pool.map(partial(build_one, donors=donors, official_root=official_root,
                                                stage=stage, family=family, required_coverage=coverage), originals))
    require(None not in postscript_names and len(set(postscript_names)) == len(expected),
            f"{prefix} contains missing or duplicate PostScript names")

    shutil.copyfile(source / "OFL.txt", stage / "OFL.txt")
    shutil.copytree(official_root / "licenses", stage / "licenses", dirs_exist_ok=True)
    shutil.copyfile(official_root / "NERD-FONTS.md", stage / "NERD-FONTS.md")
    (stage / "BUILD-NOTES.txt").write_text(
        "The included NERD-FONTS.md documents the original OpenMono Nerd release and its icon licenses.\n"
        "This build uses one-cell terminal forms and retains the four shipped OpenMono Nerd faces.\n"
        "It imports the shipped outlines for selected icons and scales supplemental symbols uniformly,\n"
        "with horizontal-only scaling for legacy computing tiles.\n",
        encoding="utf-8",
    )
    for suffix in ("ttf", "woff2"):
        require({path.name for path in (stage / suffix).iterdir()} ==
                {f"{prefix}-{style}.{suffix}" for style in expected}, f"{prefix} {suffix} styles differ")
    archive = output / f"{stage.name}.zip"
    files = sorted(path for path in stage.rglob("*") if path.is_file())
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as dest:
        for path in files:
            dest.write(path, path.relative_to(stage.parent).as_posix())
    with zipfile.ZipFile(archive) as packaged:
        require(packaged.testzip() is None, f"{archive.name} failed ZIP integrity check")
    print(f"{archive}: verified {len(expected)} TTF and {len(expected)} WOFF2 faces", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fontforge", default="fontforge")
    parser.add_argument("--work", type=Path, default=Path("openmono-nerd-build"))
    parser.add_argument("--output", type=Path, default=Path("dist"))
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--family", choices=FAMILIES, action="append", help="Build only the selected base family")
    parser.add_argument("--reuse-donors", action="store_true", help="Reuse this build's temporary FontForge outputs")
    args = parser.parse_args()
    require(args.jobs >= 1, "--jobs must be positive")
    work, output = args.work.resolve(), args.output.resolve()
    work.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    unpack(work)
    fontforge = str(Path(args.fontforge).resolve()) if Path(args.fontforge).is_file() else args.fontforge
    for family in dict.fromkeys(args.family or FAMILIES):
        build_family(family, work, output, work / "OpenMonoNerd-1.001", fontforge,
                     args.jobs, args.reuse_donors)


if __name__ == "__main__":
    main()
