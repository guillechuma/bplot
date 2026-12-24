# bplot

Good-looking plots from a CSV file and a short JSON spec. Made for agents first, and for people too.
Written in [Blood](https://github.com/anomalyco/blood).

```sh
bplot describe penguins.csv
bplot draw penguins.csv --x flipper_length_mm --y body_mass_g --color species -o plot.png
bplot draw plot.json -o plot.svg
```

Every plot comes with a report of what was drawn, what was dropped and what was guessed. Mistakes in a
spec are all reported at once, each with a suggested fix where there is one.

Only scatter plots work so far. See [the design](docs/design.md) for what comes next.

## Building

Needs Blood 0.0.21 or newer.

```sh
blood test
blood build --release bplot_cli.main -o target/bplot
```

## License of the bundled font

Inter is included under the [SIL Open Font License](assets/inter/LICENSE.txt).
