# bplot

Draw good-looking charts from a CSV or TSV file, also compressed as `.gz`, and a short JSON spec. They come out as PNG,
SVG, PDF or a web page with tooltips.
Written in [Blood](https://github.com/anomalyco/blood).

<table>
<tr>
<td width="33%"><a href="examples/trend.json"><img src="examples/trend.png" alt="Penguins with a straight fit and its band for each species"></a></td>
<td width="33%"><a href="examples/brackets.json"><img src="examples/brackets.png" alt="Boxes with p-values between them"></a></td>
<td width="33%"><a href="examples/forecast.json"><img src="examples/forecast.png" alt="Lines that go on as a dashed forecast"></a></td>
</tr>
<tr>
<td width="33%"><a href="examples/violins.json"><img src="examples/violins.png" alt="Violins with boxes inside"></a></td>
<td width="33%"><a href="examples/tokyo-night.json"><img src="examples/tokyo-night.png" alt="Lines on deep blue"></a></td>
<td width="33%"><a href="examples/own-theme.json"><img src="examples/own-theme.png" alt="Stacked bars in colors from a theme file"></a></td>
</tr>
</table>

Click a chart to see its spec, or [browse all 40](examples/README.md).

[Documentation](docs/README.md) · [Gallery](examples/README.md) · [Build from source](#building)

## Why bplot

- **It says what it drew.** Every chart comes with a report: how many rows were read, drawn and left out, what was
  guessed, and what may mislead, such as points that hide each other or colors that are hard to tell apart.
- **Data work stays in the spec.** Filter, join and reshape with SQL, without another script beside the chart.
- **Titles can't go stale.** Numbers in a title can come from the data, so they change with it.
- **Mistakes are explained.** A wrong name or key gives its place, what is allowed there and usually a fix. That helps
  agents as much as people.
- **It is one program that works offline.** The font is built in, so a PNG looks the same on every machine.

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

The whole guide is in the program, and [the same pages are here](docs/README.md) to read in a browser.

| Task | Command | Page |
|---|---|---|
| Get started | `bplot guide quick` | [Start here](docs/guide/quick.md) |
| Choose a chart | `bplot guide charts` | [Charts](docs/guide/charts.md) |
| Copy a working spec | `bplot guide recipes` | [Gallery](examples/README.md) |
| Understand aggregation, trends and intervals | `bplot guide stats` | [Stats](docs/guide/stats.md) |
| Set labels, scales, order and shapes | `bplot guide style` | [Style](docs/guide/style.md) |
| Choose a background and colors | `bplot guide themes` | [Themes](docs/guide/themes.md) |
| Put several plots on one page | `bplot guide figures` | [Figures](docs/guide/figures.md) |
| Filter, join or reshape data | `bplot guide sql` | [SQL](docs/guide/sql.md) |
| Investigate missing rows or hidden labels | `bplot guide reports` | [Reports](docs/guide/reports.md) |
| Look up spec keys | `bplot guide keys` | [Every key](docs/guide/keys.md) |

`bplot guide` prints everything but the recipes and the keys, and `bplot schema` the JSON Schema.
For scripts, `describe`, `check` and `draw` print JSON reports when piped or given `--json`.
See the [agent skill](skills/bplot/SKILL.md) for a plotting workflow and the
[design notes](docs/design.md) for implementation details.

## Building

Needs Blood 0.0.23 or newer. On Linux, `--lto thin` also needs `ld.lld`, from the `lld` package.

```sh
blood pkg fetch            # once, and after a change to package.lock
blood test
blood build --release --lto thin bplot_cli.main -o target/bplot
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

## License

bplot is under the [MIT License](LICENSE). The bundled font and colors have their own:

OpenMono Nerd Regular and Bold are embedded as glyph outlines under the
[SIL Open Font License](assets/openmono/OFL.txt). SVG keeps text editable and uses a monospace
fallback if OpenMono is not installed. PDFs include the characters they use. [Sources and licenses of the color palettes](assets/palettes.md).
