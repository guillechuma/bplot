# bplot

Draw PNG, SVG, PDF and HTML charts from CSV or TSV files, also compressed as `.gz`. Start with command-line flags, then save an editable
JSON spec. Every chart comes with a report of what was drawn, dropped or inferred.
Written in [Blood](https://github.com/anomalyco/blood).

![Visits in three cities over time, with a target at 200](examples/lines.png)

[See the spec](examples/lines.json) · [Browse all 40 examples](examples/README.md) · [Build from source](#building)

## Make your first chart

Run these commands from the repository root with `bplot` on your PATH. If you just built it,
use `./target/bplot` instead.

```sh
bplot describe examples/penguins.csv --rows 3
bplot draw examples/penguins.csv --x flipper_length_mm --y body_mass_g --color species --save-spec penguins.json -o penguins.png
```

Open `penguins.png`. Each dot is a penguin. The report says **342 of 344 rows drawn**:
two rows are missing measurements. Check the report before drawing conclusions.

### Look at it in the terminal

```sh
bplot show examples/penguins.csv --x flipper_length_mm --y body_mass_g --color species
```

`show` takes the same flags or a spec, writes no file, and also works over SSH. Kitty, Ghostty, WezTerm and Rex show the
picture itself. Other terminals, and tmux, get dots, blocks and letters. `--style characters` or `--style image` chooses.

### Edit, check and export

```sh
bplot edit penguins.json 'labels.title=Body mass and flipper length' legend=top -w
bplot check penguins.json
bplot draw penguins.json -o penguins.svg   # or .pdf
bplot draw penguins.json -o penguins.html
```

The `.html` file is the same picture as a web page. Point at a dot, a bar or a line to see its numbers. It is one file
that loads nothing, so it can be mailed.

Without `-w`, `edit` previews the changed JSON. With the optional viewer installed,
`bplot view penguins.json` follows changes to both the spec and its data.

Use `--save-spec` to draw and save a spec in an existing folder. Data paths are relative to
the saved spec, so keep that relationship when moving files. Use `--spec` instead to print
the JSON without drawing or rewriting paths.

### Change the theme and colors

```sh
bplot draw penguins.json --theme dark -o dark.png
bplot edit penguins.json theme=print -w
bplot edit penguins.json scales.color.palette=tol-bright -w
bplot edit penguins.json 'scales.color.palette=["#3d5a80","#ee6c4d","#98c1d9"]' -w
```

The themes are `light`, `dark`, `print`, `minimal` and `tokyo-night`. For your own, save the parts you want to
change in a file, and name it in any spec with `"theme": "brand.json"`:

```json
{"base": "light", "paper": "#fbf7f0", "ink": "#22333b", "colors": ["#1d4e6b", "#e07a4f", "#7fb7be"]}
```

There are also ten palettes, for names, amounts and numbers around a middle. The report warns when your own
colors are faint or hard to tell apart, also for people with red-green color blindness.

### Filter rows before plotting

For a single file, the SQL table is called `data`. This query selects the fourth quarter:

```sh
bplot draw examples/sales.csv --query "SELECT * FROM data WHERE quarter = 'Q4'" --geom bar --x product --y revenue -o sales.png
```

For multiple files, [name the tables in the spec](examples/joined.json).
Use `bplot describe examples/joined.json --rows 3` to inspect the query result.

### Let the data write the numbers in a title

A typed number can be wrong, or out of date after the next export. Name it under `facts`, with the SQL that finds it:

```json
"facts": {"best": "SELECT product, revenue FROM data ORDER BY revenue DESC LIMIT 1"},
"labels": {"title": "{best.product} had the best quarter: {best.revenue:.0f}"}
```

bplot fills in the braces each time it draws, and lists the numbers before rounding in its report.
[See a full spec](examples/headline.json).

### Put several plots on one page

A spec with `plots` is a figure. Its panels line up, a name keeps its color in every plot, and one legend explains
the colors. `layout` says where the plots go, and `size` can be the width of a journal page:

```json
{"data": "penguins.csv", "plots": [{"aes": ..., "layers": ...}, ...], "layout": ["aab", "aac"], "size": "180mm"}
```

![Three plots of penguins with the letters a, b and c](examples/figure.png)

[See a full spec](examples/figure.json), or run `bplot guide figures`.

## Find help

| Task | Command |
|---|---|
| Get started or read the full guide | `bplot guide quick` or `bplot guide` |
| Choose a chart or copy a working spec | `bplot guide charts` or `bplot guide recipes` |
| Understand aggregation, trends and intervals | `bplot guide stats` |
| Set labels, colors, scales and ordering | `bplot guide style` |
| Choose a background and colors | `bplot guide themes` |
| Put several plots on one page | `bplot guide figures` |
| Filter, join or reshape data | `bplot guide sql` |
| Investigate missing rows or hidden labels | `bplot guide reports` |
| Look up spec keys or get JSON Schema | `bplot guide keys` or `bplot schema` |

For scripts, `describe`, `check` and `draw` print JSON reports when piped or given `--json`.
See the [agent skill](skills/bplot/SKILL.md) for a plotting workflow and the
[design notes](docs/design.md) for implementation details.

## Building

Needs Blood 0.0.23 or newer.

```sh
blood pkg fetch            # once, and after a change to package.lock
blood test
blood build --release bplot_cli.main -o target/bplot
python3 tools/test_help.py  # optional: run the help examples
```

That is all `bplot` needs. The window of `bplot view` is a second program, which `bplot` looks for next to
itself and on the `PATH`:

```sh
tools/view.sh test     # needs no window
tools/view.sh build
```

On Linux it needs a Vulkan driver, the development packages for Wayland, XCB, xkbcommon, FreeType, HarfBuzz and
Fontconfig, and [wgpu-native](https://github.com/gfx-rs/wgpu-native/releases) v29, unpacked into
`~/.local/wgpu-native` or the folder in `WGPU_NATIVE`.

## Licenses of the bundled font and colors

OpenMono Nerd Regular and Bold are embedded as glyph outlines under the
[SIL Open Font License](assets/openmono/OFL.txt). SVG keeps text editable and uses a monospace
fallback if OpenMono is not installed. PDFs include the characters they use. [Sources and licenses of the color palettes](assets/palettes.md).
