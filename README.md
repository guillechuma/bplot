# bplot

**Turn data into charts, and hear what might be wrong with them.**

One command makes a chart that is ready for a paper, a report or a slide, as PNG, SVG, PDF or a web page with tooltips.
bplot then says what it drew, what it left out and what may mislead.

<table>
<tr>
<td width="50%"><a href="examples/night-trains.json"><img src="examples/night-trains.png" alt="Passengers of three night trains with a dashed forecast, on a dark theme"></a></td>
<td width="50%"><a href="examples/warming.json"><img src="examples/warming.png" alt="A heatmap of warmer and warmer months"></a></td>
</tr>
<tr>
<td width="50%"><a href="examples/coffee.json"><img src="examples/coffee.png" alt="Coffee lots by altitude and score, with bubbles sized by price"></a></td>
<td width="50%"><a href="examples/commutes.json"><img src="examples/commutes.png" alt="Violins of commute times in three cities"></a></td>
</tr>
<tr>
<td width="50%"><a href="examples/trend.json"><img src="examples/trend.png" alt="Penguins with a straight fit and its band for each species"></a></td>
<td width="50%"><a href="examples/brackets.json"><img src="examples/brackets.png" alt="Boxes with p-values between them"></a></td>
</tr>
</table>

Click a chart to see its spec, or [browse all 46](examples/README.md).

[Install](#install) · [First chart](#make-your-first-chart) · [Documentation](docs/README.md) · [Gallery](examples/README.md)

## Install

On Linux (x86-64 or ARM) or a Mac with Apple silicon:

```sh
curl -fsSL https://github.com/guillechuma/bplot/releases/latest/download/install.sh | sh
```

It puts one program, `bplot`, in `~/.local/bin`. Run it again to update. To choose another folder, end the command with
`BPLOT_INSTALL_DIR=/your/folder sh`. You can also download the program from the
[releases](https://github.com/guillechuma/bplot/releases).

Linux needs glibc 2.34 or newer, as in Ubuntu 22.04, Debian 12 and RHEL 9. On other systems, you can try to
[build it](#build-it-yourself).

## Make your first chart

The examples use files from this repository. In a copy of it, run:

```sh
bplot draw examples/penguins.csv --x flipper_length_mm --y body_mass_g --color species -o penguins.png
```

Each dot in `penguins.png` is a penguin. For your own data, use a CSV, TSV, JSON, Parquet or Arrow (Feather)
file, and start with `bplot describe FILE` to see its columns.

To look at a chart without leaving the terminal, also over SSH, use `show` with the same flags:

```sh
bplot show examples/penguins.csv --x flipper_length_mm --y body_mass_g --color species
```

## It tells you when a chart misleads

This file has daily visits to three cities, but the command forgets to say so:

```console
$ bplot draw examples/visits.csv --geom line --x day --y visits -o visits.png
wrote visits.png
175 of 180 rows drawn
  x: day, 2024-02-18 to 2025-01-01
  y: visits, 83.96 to 220.04
warning: 5 of 180 rows aren't drawn: 5 in `visits` missing
warning: layers[0]: the line goes up and down at the same x in 110 places, because several rows share it
  try: set `stat` to `mean` or `sum`, or split the lines with `aes.color` or `aes.group`
```

Add `--color city`, and each city gets its own line. The second warning is gone, and the first still tells you about the
missing days. bplot also warns about points that hide each other and colors that are hard to tell apart.
[More about reports](docs/guide/reports.md).

## Why bplot

- **Mistakes are explained.** A wrong name or key gives its place, what is allowed there and usually a fix.
- **Charts can be revised.** `--save-spec` keeps a chart as a short JSON file to edit, check and draw again.
- **Titles can't go stale.** Numbers in a title can come from the data, so they change with it.
- **It handles big files.** A bar chart of 24.7 million rows, from an 856 MB file, took about 4 seconds and 2.5 GB of
  memory on an Intel i7-12700.
- **It is one program that works offline.** The font is built in, so a PNG looks the same on every machine.
- **It works well with AI agents.** Reports and errors are JSON when piped, and there is a
  [skill](skills/bplot/SKILL.md) that teaches agents to use it.

## Do more

**Revise a chart.** Save its spec, then change it by name:

```sh
bplot draw examples/penguins.csv --x flipper_length_mm --y body_mass_g --color species --save-spec penguins.json -o penguins.png
bplot edit penguins.json 'labels.title=Body mass and flipper length' legend=top theme=dark -w
bplot draw penguins.json -o penguins.html
```

**Filter with SQL.** The file is the table `data`:

```sh
bplot draw examples/sales.csv --query "SELECT * FROM data WHERE quarter = 'Q4'" --geom bar --x product --y revenue -o sales.png
```

**Put several plots on one page,** with panels that line up and one legend. [See this spec](examples/figure.json):

![Three plots of penguins with the letters a, b and c](examples/figure.png)

The whole guide is in the program, and here to read in a browser:

| To | Read | Or run |
|---|---|---|
| Get started | [Start here](docs/guide/quick.md) | `bplot guide quick` |
| Choose a chart | [Charts](docs/guide/charts.md) | `bplot guide charts` |
| Copy a working spec | [Gallery](examples/README.md) | `bplot guide recipes` |
| Add trends, intervals and p-values | [Stats](docs/guide/stats.md) | `bplot guide stats` |
| Set labels, scales, order and paper sizes | [Style](docs/guide/style.md) | `bplot guide style` |
| Choose or make a theme and palette | [Themes](docs/guide/themes.md) | `bplot guide themes` |
| Lay out several plots | [Figures](docs/guide/figures.md) | `bplot guide figures` |
| Filter, join, and put numbers in titles | [SQL](docs/guide/sql.md) | `bplot guide sql` |
| Understand a report | [Reports](docs/guide/reports.md) | `bplot guide reports` |
| Look up a key | [Every key](docs/guide/keys.md) | `bplot guide keys` |

`bplot view` opens a window that follows changes to a spec and its data. It is a [separate program](docs/viewer.md).

## Build it yourself

The name is short for Blood plot, after [Blood](https://github.com/anomalyco/blood), the language it is written in.
Install Blood 0.0.25 or newer, and on Linux the `lld` package, then:

```sh
git clone https://github.com/guillechuma/bplot.git && cd bplot
blood pkg fetch
blood build --release --lto thin bplot_cli.main -o target/bplot
```

The program is `target/bplot`. It needs no other files, so copy it to any folder on your `PATH`.

## Develop

```sh
blood test
python3 tools/test_help.py  # runs the help examples with target/bplot
```

The [design notes](docs/design.md) explain how bplot works inside, and why.

## License

bplot is under the [MIT License](LICENSE). The bundled font and colors have their own:

OpenMono Nerd Regular and Bold are embedded as glyph outlines under the
[SIL Open Font License](assets/openmono/OFL.txt). SVG keeps text editable and uses a monospace
fallback if OpenMono is not installed. PDFs include the characters they use. [Sources and licenses of the color palettes](assets/palettes.md).
