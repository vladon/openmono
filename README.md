<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="images/cover-light.png">
    <img alt="OpenMono set large on its cell grid, with the cap height, x-height, baseline and descender marked, and the counts of styles, weights, widths and ligatures" src="images/cover-dark.png">
  </picture>
</p>

<p align="center">
  <br>
  <a href="https://opencode.ai"><picture><source media="(prefers-color-scheme: dark)" srcset="https://opencode.ai/brand/badges/opencode-built-with-a-dark-20.svg"><img alt="Built with OpenCode" src="https://opencode.ai/brand/badges/opencode-built-with-a-light-20.svg" height="20"></picture></a>
  &nbsp;
  <a href="https://opencode.ai"><picture><source media="(prefers-color-scheme: dark)" srcset="https://opencode.ai/brand/badges/opencode-works-with-a-dark-20.svg"><img alt="Works with OpenCode" src="https://opencode.ai/brand/badges/opencode-works-with-a-light-20.svg" height="20"></picture></a>
  <br>
  <br>
</p>

OpenMono is a monospace family for code and terminals. It has 90 styles:
9 weights, 5 widths, upright and italic. Code ligatures are on by default,
and each ligature keeps its cells, so columns line up. OpenMono is free
under the [SIL Open Font License 1.1](OFL.txt).

OpenMono is built on [Iosevka](https://github.com/be5invis/Iosevka) by
Belleve Invis. Anomaly builds it with Punch, a type editor for monospace
fonts.

- [Install](#install)
- [Use on the web](#use-on-the-web)
- [Use in an editor or a terminal](#use-in-an-editor-or-a-terminal)
- [Styles](#styles)
- [Ligatures](#ligatures)
- [Alternates](#alternates)
- [OpenMono Nerd](#openmono-nerd)
- [OpenMono Kinky](#openmono-kinky)
- [Build](#build)
- [Credits](#credits)
- [License](#license)

To see every style and try the font, go to
[openmono.com](https://openmono.com).

## Install

Download all three families from [openmono.com](https://openmono.com). For
OpenMono alone, download `OpenMono-<version>.zip` from the
[latest release](https://github.com/anomalyco/openmono/releases/latest) and
unzip it. Use the files in `ttf/` on the desktop. Use the files in `woff2/`
on the web.

### macOS

1. Open the `ttf` folder.
2. Select all the files, then open them in Font Book.
3. Click **Install**.

Or copy the files to `~/Library/Fonts`:

```sh
cp ttf/*.ttf ~/Library/Fonts/
```

A Homebrew cask is not available yet.

### Linux

```sh
mkdir -p ~/.local/share/fonts/OpenMono
cp ttf/*.ttf ~/.local/share/fonts/OpenMono/
fc-cache -f
```

### Windows

1. Open the `ttf` folder.
2. Select all the files.
3. Right-click the files, then click **Install** (or **Install for all
   users**).

## Use on the web

Copy the WOFF2 files that you need to your site. Add one `@font-face` rule
for each file. Set `font-weight`, `font-stretch` and `font-style` to match
the file.

```css
@font-face {
  font-family: "OpenMono";
  src: url("/fonts/OpenMono-Regular.woff2") format("woff2");
  font-weight: 400;
  font-stretch: 100%;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "OpenMono";
  src: url("/fonts/OpenMono-Italic.woff2") format("woff2");
  font-weight: 400;
  font-stretch: 100%;
  font-style: italic;
  font-display: swap;
}

code, pre {
  font-family: "OpenMono", ui-monospace, monospace;
}
```

Ligatures are on by default. To turn them off, or to turn on alternates,
use `font-feature-settings`:

```css
/* No ligatures */
code, pre { font-feature-settings: "calt" 0; }

/* Ligatures, a zero with a tall slash and a double-storey g */
code, pre { font-feature-settings: "calt" 1, "cv01" 1, "cv04" 1; }
```

`font-stretch` values for the widths:

| Width | `font-stretch` | Cell (units of 1000) |
|-|-|-|
| Normal | `100%` | 600 |
| SemiCondensed | `87.5%` | 562 |
| Condensed | `75%` | 525 |
| ExtraCondensed | `62.5%` | 488 |
| UltraCondensed | `50%` | 450 |

[`specimen/fonts.css`](specimen/fonts.css) has an `@font-face` rule for
all 90 styles.

## Use in an editor or a terminal

Install the fonts first. The family name is `OpenMono`. For a narrower
width, use the width in the name, for example `OpenMono Condensed`.

In a terminal, use [OpenMono Nerd](#openmono-nerd). Every character in it
is one cell wide. In OpenMono, the arrows and some other symbols are two
cells wide, which suits an editor.

### VS Code

In `settings.json`:

```jsonc
{
  "editor.fontFamily": "OpenMono",
  // VS Code turns ligatures off by default. true turns them on.
  "editor.fontLigatures": true,
  // Or list the features. Keep 'calt' for ligatures.
  // "editor.fontLigatures": "'calt', 'cv01', 'cv04'",
  "terminal.integrated.fontFamily": "OpenMono Nerd"
}
```

### Zed

In `settings.json`:

```jsonc
{
  "buffer_font_family": "OpenMono",
  "buffer_font_features": { "calt": true, "cv01": true, "cv04": true },
  "terminal": { "font_family": "OpenMono Nerd" }
}
```

### Ghostty

In `~/.config/ghostty/config`:

```
font-family = OpenMono Nerd
font-feature = cv01
font-feature = cv04
# No ligatures:
# font-feature = -calt
```

## Styles

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/weights-light.png">
  <img alt="The nine OpenMono weights, Thin to Black, each with its italic" src="images/weights-dark.png">
</picture>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/widths-light.png">
  <img alt="The five OpenMono widths at the same size, with the number of columns that fit in the same line" src="images/widths-dark.png">
</picture>

Each style is one file. There are 90 in each family: 9 weights × 5 widths
× upright and italic. The italic has an angle of 11.8°. Each style has
3,527 characters: Latin (with Vietnamese and IPA), Greek, Cyrillic, Armenian,
punctuation, currency, letterlike symbols, number forms, arrows, math
operators, technical and keyboard symbols, box drawing, blocks and geometric
shapes. U+10C0DE draws the OpenCode logo: a one-colour mark, one cell wide,
that takes the text colour.

Each file is named `OpenMono-<Style>.ttf` (or `.woff2`). This table shows
`<Style>` for each upright style:

| Weight | CSS | Normal | SemiCondensed | Condensed | ExtraCondensed | UltraCondensed |
|-|-|-|-|-|-|-|
| Thin | 100 | `Thin` | `SemiCondensedThin` | `CondensedThin` | `ExtraCondensedThin` | `UltraCondensedThin` |
| ExtraLight | 200 | `ExtraLight` | `SemiCondensedExtraLight` | `CondensedExtraLight` | `ExtraCondensedExtraLight` | `UltraCondensedExtraLight` |
| Light | 300 | `Light` | `SemiCondensedLight` | `CondensedLight` | `ExtraCondensedLight` | `UltraCondensedLight` |
| Regular | 400 | `Regular` | `SemiCondensed` | `Condensed` | `ExtraCondensed` | `UltraCondensed` |
| Medium | 500 | `Medium` | `SemiCondensedMedium` | `CondensedMedium` | `ExtraCondensedMedium` | `UltraCondensedMedium` |
| SemiBold | 600 | `SemiBold` | `SemiCondensedSemiBold` | `CondensedSemiBold` | `ExtraCondensedSemiBold` | `UltraCondensedSemiBold` |
| Bold | 700 | `Bold` | `SemiCondensedBold` | `CondensedBold` | `ExtraCondensedBold` | `UltraCondensedBold` |
| ExtraBold | 800 | `ExtraBold` | `SemiCondensedExtraBold` | `CondensedExtraBold` | `ExtraCondensedExtraBold` | `UltraCondensedExtraBold` |
| Black | 900 | `Black` | `SemiCondensedBlack` | `CondensedBlack` | `ExtraCondensedBlack` | `UltraCondensedBlack` |

For an italic, add `Italic` to the name: `OpenMono-Italic`,
`OpenMono-BoldItalic`, `OpenMono-CondensedLightItalic`.

## Ligatures

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/ligatures-light.png">
  <img alt="Four ligatures shown as typed and as drawn on the same cells, then all 55 in groups" src="images/ligatures-dark.png">
</picture>

Ligatures are in `calt`, so most editors and browsers show them by default.
A ligature takes the same number of cells as the characters you type.

Of the 55, 41 draw a new shape. The other 14 keep their characters and move
them so that they read as one sign: `||` `|||` `*/` `::` `:::` `:=` `=:` `:-`
`:+` `<:` `:>` `<*` `*>` `<*>`.

| Group | Ligatures |
|-|-|
| Arrows | `->` `-->` `--->` `->>` `<-` `<--` `<<-` `<->` `<-->` `=>` `==>` `=>>` `<==` `<=>` `<==>` `>->` `<-<` `>=>` `<=<` |
| Equality and comparison | `==` `===` `!=` `!==` `!===` `<=` `>=` `<>` |
| Logic and pipes | `\|\|` `\|\|\|` `\|>` `<\|` `<\|>` |
| Comments and tags | `*/` `<!--` `<!---` `</` `/>` `</>` |
| Punctuation runs | `::` `:::` `:=` `=:` `:-` `:+` `<:` `:>` `<*` `*>` `<*>` `+++` `---` `___` `###` |
| Markdown checkboxes | `- [ ]` `- [x]` |

The strict `===`, `!==` and `!===` have three lines, so they never look
like `==` and `!=`.

These stay plain, so code reads as typed: `<<` `>>` `<<<` `>>>` `<<=`
`>>=`, tilde runs such as `~~~` `~>` `<~`, and closing generics such as
`Vec<Vec<u8>>`.

The same feature moves some other pairs of punctuation a little closer, such
as `//`, `??` and `?.`. A checkbox with a capital X, `- [X]`, draws the
checked box too.

## Alternates

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/alternates-light.png">
  <img alt="The four optional letters: the default in outline next to the alternate" src="images/alternates-dark.png">
</picture>

Each style has four optional alternates. They are off by default.

| Feature | Default | Alternate |
|-|-|-|
| `cv01` | Zero with a dot | Zero with a tall slash |
| `cv02` | Double-storey a | Single-storey a |
| `cv03` | f with a flat hook | Tailed f, with the bar at the x-height |
| `cv04` | Single-storey g | Double-storey g |

Turn them on with `font-feature-settings` in CSS, or in your editor's
settings. See [Use on the web](#use-on-the-web) and
[Use in an editor or a terminal](#use-in-an-editor-or-a-terminal).

## OpenMono Nerd

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/nerd-poster-light.png">
  <img alt="A git branch icon and the word Nerd in OpenMono Nerd Bold, drawn as outlines with their points on the cell grid. The metric lines and the line height are marked" src="images/nerd-poster-dark.png">
</picture>

OpenMono Nerd is OpenMono with the [Nerd Fonts](https://www.nerdfonts.com)
icons, for terminals. Prompts, git tools, file lists and status bars draw
with these icons.

Every character is one cell wide, so columns stay lined up. That includes
every icon, and the arrows, the ellipsis and the other symbols that are two
cells wide in OpenMono. Only the three long arrows `⟵ ⟶ ⟷` are left out,
because they can't be one cell wide. The letters, the ligatures and the
optional letters are the same as OpenMono.

OpenMono Nerd also has the symbols that OpenCode's terminal interface draws:
status marks such as `✓`, `✗` and `⚠`, tool icons, and the block graphics of
its spinner. Each is one cell wide, so they don't fall back to another font.

It comes in four styles: Regular, Bold, Italic and Bold Italic. Download
`OpenMonoNerd-<version>.zip` from the
[latest release](https://github.com/anomalyco/openmono/releases/latest).

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/nerd-icons-light.png">
  <img alt="OpenMono Nerd in numbers: 10,876 icons, 16 icon sets, 4 styles, one cell each. Then a sample of the icons: Powerline, git, file types, systems and status" src="images/nerd-icons-dark.png">
</picture>

Set it as your terminal font. The family name is `OpenMono Nerd`.
Some font pickers list only fonts in which every character has the same
width. They list OpenMono Nerd. They can leave out OpenMono and OpenMono
Kinky, because those draw some symbols two cells wide.

| Terminal | Setting |
|-|-|
| Ghostty | `font-family = OpenMono Nerd` |
| WezTerm | `config.font = wezterm.font("OpenMono Nerd")` |
| kitty | `font_family OpenMono Nerd` |
| Alacritty | `[font.normal]` `family = "OpenMono Nerd"` |
| iTerm2 | Settings > Profiles > Text > Font |
| VS Code | `"terminal.integrated.fontFamily": "OpenMono Nerd"` |

To turn the ligatures off in the terminal, use `font-feature = -calt` in
Ghostty, `disable_ligatures always` in kitty, or
`harfbuzz_features = { "calt=0" }` in WezTerm.

[OpenCode](https://opencode.ai) in a terminal, set in OpenMono Nerd:

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/nerd-opencode-light.png">
  <img alt="A session in the OpenCode terminal app, set in OpenMono Nerd: a prompt, an edit with its diff, a file list with icons, and the reply" src="images/nerd-opencode-dark.png">
</picture>

The icons come from the icon sets that Nerd Fonts collects, each under its
own license. [`fonts/OpenMonoNerd/NERD-FONTS.md`](fonts/OpenMonoNerd/NERD-FONTS.md)
lists them, and the [`licenses`](fonts/OpenMonoNerd/licenses/) folder next to
it has the license text and the copyright line of each set.

## OpenMono Kinky

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/kinky-poster-light.png">
  <img alt="The word Kinky in OpenMono Kinky Bold, drawn as an outline with its points on the cell grid. The metric lines and the line height are marked, and the tail of i, the loop of k and the tail of y are in pink" src="images/kinky-poster-dark.png">
</picture>

OpenMono Kinky is OpenMono, but kinky. Eleven letters get
alternate shapes as their default shapes. Everything else is the same: the
cells, the ligatures and the 90 styles. It has no `cv01` to `cv04`, because
those four letters are among its defaults. It is a separate family with its own
name, `OpenMono Kinky`, so you can install it next to OpenMono. Download
`OpenMonoKinky-<version>.zip` from the
[latest release](https://github.com/anomalyco/openmono/releases/latest).

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/kinky-letters-light.png">
  <img alt="The eleven letters that change, each shown in OpenMono as an outline and in OpenMono Kinky in pink" src="images/kinky-letters-dark.png">
</picture>

The eleven shapes:

- A zero with a tall slash
- A Q with a curly tail
- A single-storey a
- A tailed f
- A double-storey g
- An i and an l, serifed, with diagonal tails
- A cursive k
- A q with a diagonal tail
- A semi-chancery x
- A y with a turned tail

<picture>
  <source media="(prefers-color-scheme: light)" srcset="images/kinky-code-light.png">
  <img alt="A sentence that uses all eleven letters, and a code sample, in OpenMono Kinky" src="images/kinky-code-dark.png">
</picture>

## Build

Iosevka draws every style natively. Each weight and width is its own
Iosevka instance. No style is made by stretching or interpolating a few
masters.

Punch, Anomaly's type editor for monospace fonts, drives the build. It adds the
names, the ligature rules, the four optional letters and the WOFF2 files.

After exporting fonts, apply the small-size `6` correction and run its checks:

```sh
uv run scripts/fix-six.py fonts
uv run tests/test_six.py
```

| Path | What it is |
|-|-|
| [`fonts/`](fonts/) | The compiled fonts, TTF and WOFF2 |
| [`specimen/`](specimen/) | The specimen page. It loads the fonts from `fonts/` |
| [`images/`](images/) | The README images. `images/src/render.sh` makes them again |
| [`site/`](site/) | The website, [openmono.com](https://openmono.com) (SolidStart, run with Bun). In `site/`, `bun install`, then `bun run dev` to run it or `bun run build` to build it into `site/.output`. Both cut the web fonts first, with `uvx` or Python 3. A push to `dev` deploys it to dev.openmono.com (Anomaly only), and `production` deploys it to openmono.com: see `.github/workflows/deploy.yml` |
| [`FONTLOG.md`](FONTLOG.md) | The design notes and the version history |

To make a release, push a tag such as `v1.000`. The release workflow zips
each family (TTF, WOFF2 and `OFL.txt`; for OpenMono Nerd also `NERD-FONTS.md`
and the `licenses` folder) and attaches the zip files to a GitHub release.

## Credits

- [Iosevka](https://github.com/be5invis/Iosevka) by Belleve Invis.
- [Nerd Fonts](https://www.nerdfonts.com) by Ryan L McIntyre, for the
  patcher and the icon collection in OpenMono Nerd.
- [Anomaly](https://anoma.ly) made OpenMono, OpenMono Nerd and OpenMono
  Kinky in Punch, a type editor for monospace fonts.

## License

OpenMono, OpenMono Nerd and OpenMono Kinky are licensed under the
[SIL Open Font License 1.1](OFL.txt).

```
Copyright (c) 2026, Anomaly.
```

[`OFL.txt`](OFL.txt) has the full copyright notices and the license text.

You can use the fonts for anything, including commercial work. You can
bundle them with apps, sites and documents. You can change them and share
your changes under the same license. You cannot sell the fonts on their
own.

<a href="https://anoma.ly">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="images/footer-light.png">
    <img alt="OpenMono, a typeface by Anomaly" src="images/footer-dark.png">
  </picture>
</a>
