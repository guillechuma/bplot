# bplot

Good-looking plots from a CSV file and a short JSON spec. Made for agents first, and for people too.
Written in [Blood](https://github.com/anomalyco/blood).

```sh
bplot guide
bplot describe examples/penguins.csv
bplot draw examples/penguins.csv --x flipper_length_mm --y body_mass_g --color species -o plot.png
bplot draw examples/lines.json -o lines.svg
```

![Lines with a target](examples/lines.png)

Add `--save-spec plot.json` to a draw command to save an editable spec alongside the image.
Data paths are relative to the spec, even if you save it in another folder. Use `--spec` instead
to print the spec without drawing.

`bplot view plot.json` opens a window that redraws when the spec or its data changes, so you can watch while an
agent works on a plot.

Files can be joined and filtered with SQL first:

```sh
bplot draw examples/sales.csv --query "SELECT * FROM data WHERE quarter = 'Q4'" --geom bar --x product --y revenue -o sales.png
```

It draws points, lines, bars, histograms, densities, boxplots, violins, trends, error bars, schedules, heatmaps, medians, shaded periods, reference lines and text, in one plot or in panels, on a light or dark background. The
[examples](examples) show what each looks like with its spec.

Every plot comes with a report of what was drawn, what was dropped and what was guessed. Mistakes in a
spec are all reported at once, each with a suggested fix where there is one.

See [the design](docs/design.md) for how it works and what comes next. For agents that read skills, there is
[one](skills/bplot/SKILL.md) that points to `bplot guide`.

## Building

Needs Blood 0.0.22 or newer.

```sh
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

## License of the bundled font

OpenMono Nerd Regular and Bold are embedded as glyph outlines under the
[SIL Open Font License](assets/openmono/OFL.txt). SVG keeps text editable and uses a monospace
fallback if OpenMono is not installed.
