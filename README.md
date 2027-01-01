# bplot

**Publication-ready charts from one command.**

bplot is a command-line charting tool built for humans and AI agents. It turns CSV, TSV, JSON, Parquet and Arrow
files into PNG, SVG, PDF or web pages with tooltips. Written in [Blood](https://github.com/anomalyco/blood),
it runs offline as a single program.

[Install](#install) · [First chart](#make-your-first-chart) · [Chart suggestions](#chart-suggestions) · [Documentation](docs/README.md) · [Gallery](examples/README.md)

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

Click a chart to see its spec, or [browse all 54](examples/README.md).

## Features

- **Many kinds of charts.** Scatter plots, lines, bars, histograms, boxes, violins, heatmaps, forest plots, step lines, hexagonal bins, contours,
  ellipses and arrows, alone or as [one figure with several panels](docs/guide/figures.md).
- **[Chart suggestions](#chart-suggestions).** `bplot suggest` examines your data, explains its recommendation and
  gives you editable specs for the chart and its alternatives.
- **[Statistics built in](docs/guide/stats.md).** Fit trends, choose a confidence level, bootstrap means,
  weight observations, and compare paired or independent groups with effect sizes.
- **[Measurements](docs/guide/units.md).** Convert compatible units, label a second axis, plot signed values
  on symlog scales, counts on square root scales and shares on logit scales, and set panel aspect ratios.
- **Distribution diagnostics.** Compare an ECDF, normal QQ plot, ridgelines and hexagonal bins with
  `bplot draw cli/fixtures/distributions.json -o coffee.png` from the repository root.
- **SQL on your files.** [Filter, join and summarize](docs/guide/sql.md) in the same command that draws the chart.
- **Charts you can revise.** `--save-spec` keeps a chart as a short JSON file to edit and draw again.
- **Helpful messages.** Errors usually suggest a fix, and [warnings](docs/guide/reports.md) point out missing rows,
  hidden points and colors that are hard to tell apart.
- **Big files.** A bar chart that counts 100 million rows, from a 2.7 GB CSV file, takes about 4 seconds and 40 MB of
  memory on an Intel i7-12700. Charts that need every value, such as box plots, usually keep only
  the columns that they use. Files compressed with gzip work the same way.
- **The same everywhere.** The font is built in, so a PNG looks the same on every machine.
- **Ready for AI agents.** Reports and errors are JSON when piped, and a [skill](skills/bplot/SKILL.md) teaches agents to
  use it.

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

Add `--style characters` for plain text in a pipeline. Use `bplot help draw` or `bplot draw --help` for command help.

## Chart suggestions

How does body mass vary across penguin species? Give `bplot suggest` the two columns and save its first choice.

```sh
bplot suggest examples/penguins.csv --x species --y body_mass_g --save-spec mass.json
bplot draw mass.json -o mass.png
```

![Body mass in grams for Adelie, Chinstrap and Gentoo penguins, with a dot for each measurement over a boxplot](docs/penguin-mass.png)

Of 344 penguins, 342 have a recorded body mass. The boxes show the median and middle half of each species’
measurements. The dots show how those measurements cluster and where the species overlap.

Use `--json` to see the column types, sample sizes, warnings and alternatives. Here, the alternative is a violin
plot with a box inside. For scripts and agents, `--spec` sends just the recommended chart to the next command.

```sh
bplot suggest examples/penguins.csv --x species --y body_mass_g --spec | bplot check -
```

Suggestions run offline. `bplot schema --suggest` prints the JSON Schema for recommendations and errors. See [the guide](docs/guide/quick.md#choosing-a-chart) for type overrides, repeated
measurements and the JSON format.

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
| Convert measurements and rates | [Units](docs/guide/units.md) | `bplot guide units` |
| Add trends, intervals and p-values | [Stats](docs/guide/stats.md) | `bplot guide stats` |
| Set labels, scales, order and paper sizes | [Style](docs/guide/style.md) | `bplot guide style` |
| Choose or make a theme and palette | [Themes](docs/guide/themes.md) | `bplot guide themes` |
| Lay out several plots | [Figures](docs/guide/figures.md) | `bplot guide figures` |
| Filter, join, and put numbers in titles | [SQL](docs/guide/sql.md) | `bplot guide sql` |
| Understand a report | [Reports](docs/guide/reports.md) | `bplot guide reports` |
| Look up a key | [Every key](docs/guide/keys.md) | `bplot guide keys` |

`bplot view` opens a window that follows changes to a spec and its data. It is a [separate program](docs/viewer.md).

## Build it yourself

The name is short for Blood plot. Install [Blood](https://github.com/anomalyco/blood) 0.0.30 or newer, and on
Linux the `lld` package. The repo pins 0.0.30, and a newer Blood offers to download that version. Then:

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
python3 tools/test_contract.py  # replays the gallery and checks CLI behavior
```

See [how the engine works](docs/architecture.md), the [contributor guide](CONTRIBUTING.md) and the
[original design notes](docs/design.md).

## License

bplot is under the [MIT License](LICENSE). The bundled font and colors have their own:

OpenMono Nerd Regular and Bold are embedded as glyph outlines under the
[SIL Open Font License](assets/openmono/OFL.txt). SVG keeps text editable and uses a monospace
fallback if OpenMono is not installed. PDFs include the characters they use. [Sources and licenses of the color palettes](assets/palettes.md).
