# bplot

Good-looking plots from a CSV file and a short JSON spec. Made for agents first, and for people too.
Written in [Blood](https://github.com/anomalyco/blood).

```sh
bplot guide
bplot describe penguins.csv
bplot draw penguins.csv --x flipper_length_mm --y body_mass_g --color species -o plot.png
bplot draw plot.json -o plot.svg
```

![Lines with a target](examples/lines.png)

Files can be joined and filtered with SQL first:

```sh
bplot draw sales.csv --query "SELECT * FROM data WHERE quarter = 'Q4'" --geom bar --x product --y revenue
```

It draws points, lines, bars, histograms, densities, boxplots, violins, trends, error bars, schedules, heatmaps, medians, shaded periods, reference lines and text, in one plot or in panels, on a light or dark background. The
[examples](examples) show what each looks like with its spec.

Every plot comes with a report of what was drawn, what was dropped and what was guessed. Mistakes in a
spec are all reported at once, each with a suggested fix where there is one.

See [the design](docs/design.md) for how it works and what comes next. For agents that read skills, there is
[one](skills/bplot/SKILL.md) that points to `bplot guide`.

## Building

Needs Blood 0.0.21 or newer.

```sh
blood test
blood build --release bplot_cli.main -o target/bplot
```

## License of the bundled font

Inter is included under the [SIL Open Font License](assets/inter/LICENSE.txt).
