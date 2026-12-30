<!-- Written by tools/update_guide.sh from bplot guide quick. Change cli/guide.blood instead. -->

# bplot guide

bplot turns a data file and a small JSON spec into a PNG, SVG, PDF or web page.

This page is also `bplot guide quick`. To try it, put your own file and columns in place of the sample
sales data, which is in bplot's repository:

    bplot describe examples/sales.csv --rows 3
    bplot draw examples/sales.csv --geom bar --x product --y revenue --stat sum --save-spec plot.json -o plot.png
    bplot check plot.json
    bplot edit plot.json 'labels.title=Revenue by product' legend=top -w
    bplot draw plot.json -o plot.svg

Use `bplot guide charts` to choose a plot, `stats` for calculations, `units` for conversions, `style` for labels and scales,
`themes` for backgrounds and colors, `figures` for several plots on one page, `sql` for joins, and `reports` to
check the result. See `keys` for valid options and `recipes` for examples.

## Choosing a chart

Run `bplot suggest data.csv --x month --y sales --json` for a checked starting point. Omit `--y` for a
distribution. Use `--query` to select the rows first. Check inferred meanings against the question.
Use `--x-type category` for numeric labels, `--x-levels low,medium,high` for ordered labels, or
`--y-type number` for a measurement. Only pass `--group subject` for repeated measurements of known
subjects with one value per subject and ordered x position. A missing ID on a usable pair returns
`missing_group`. Supply the ID, filter the row with `--query`, or omit `--group`.

On success, version 1 has `ok`, `rows`, `complete`, `x`, optional `y` and `group`, `recommended` and
`alternatives`. Profiles give meaning, role and whether inferred. Missing and unreadable counts cover
all rows. Frequencies and distinct counts use complete cases. Each choice must draw that same count.
For example, bplot omits proportions when missing color labels would change the denominator.
Named frequencies omit IDs and fields with more than 30 levels.

Use `bplot schema --suggest` for the success and failure formats of `suggest --json`. Each choice has
an `id`, a human `reason`, a stable `reason_code`, `evidence`, `spec`, `warnings` and `notes`. The evidence
includes `complete`. For `repeated_pairs`, `distinct_pairs` counts unique coordinates. For `overplotting`,
`hidden_fraction` measures the fraction of point centers obscured in the candidate scatter plot.
Branch on IDs and codes. Inspect warnings before using a choice. On failure read `errors`.

To inspect the violin alternative for the example below, run from the repo root with jq installed.

    bplot suggest examples/penguins.csv --x species --y body_mass_g --json > choices.json
    jq -e '.alternatives[] | select(.id == "violin_box") | .spec' choices.json > violin.json
    bplot check violin.json
    bplot draw violin.json -o violin.png --json > report.json
    jq '{rows, warnings, notes}' report.json

Pipe `bplot suggest data.csv --x month --y sales --spec | bplot check -` from the same directory.
Use `--save-spec plots/chart.json` to rebase paths. Saving requires a .json path and excludes --spec. Run `draw` on the chosen spec and
inspect the result. A chart can pass checks and still answer the wrong question.

## Writing a spec by hand

1. `bplot describe data.csv` lists the columns, what they seem to mean, and their values. It reads
   CSV, TSV, JSON, Parquet and Arrow (Feather) files, also compressed with gzip, such as `data.csv.gz`.
   JSON is a list of objects or JSON Lines, with one object for each row.
   Save Excel files as CSV first. The error for one says how. If a warning says `not_utf8`, run the
   command in it and use the new file, or letters such as é and ñ are missing from the plot.
2. Write `plot.json`:

       {"data": "data.csv",
        "aes": {"x": "month", "y": "sales", "color": "region"},
        "layers": [{"geom": "line"}],
        "labels": {"title": "Sales doubled in the north"}}

3. `bplot draw plot.json -o plot.png` draws it and prints a report. `.svg` and `.pdf` work too, and text in them stays text.
   `.html` is the same picture as a web page in one file, which shows the numbers of the point, bar or place on a line
   under the pointer. Keyboard users can focus the chart with Tab, step through marks with the arrow
   keys and dismiss the tooltip with Escape. Check the plot as a `.png` too.
4. Read the report's `warnings` and `notes`, then look at the picture.

When a title quotes a number from the data, let bplot fill it in, so that it can't be wrong or out of date:
`"facts": {"top": "SELECT max(sales) FROM data"}` and `"title": "Sales reached {top:,.0f}"`. See `bplot guide sql`.

To change a spec, edit the file, or use `bplot edit plot.json labels.title="New title" legend=top -w`.

The paths are the ones errors use. Quote changes containing brackets or JSON in the shell:
`bplot edit plot.json 'layers[+]={"geom":"text"}' -w` adds a layer. `legend=` removes a key.
For an empty title, use `'labels.x=""'`. Without `-w`, edit prints the changed spec.

To show a person the plot while you work on it, run `bplot view plot.json` once. It opens a window and returns.
The window follows every change to the spec and its data. A spec with mistakes keeps the last plot, with the
mistakes over it. Agents should still draw and inspect a PNG.

`bplot show` puts a plot in a person's own terminal, also over SSH, and takes a spec or the flags of `draw`. It is
the picture itself in Kitty, Ghostty, WezTerm and Rex, and dots, blocks and letters in others. It is for a quick look:
characters leave out faint grid lines, and points that are close together blur. Agents see little of it, because
their commands have no terminal.

With flags such as `--x`, `-` reads the data from standard input: `grep -v test runs.csv | bplot draw - --x day --y ms -o plot.png`.
When drawing from flags, add `--spec` to print the JSON instead of drawing. To draw and save a reusable spec, use
`--save-spec reports/plot.json`. The folder must exist. Data paths are relative to the saved spec.

## The parts of a spec

- `aes` maps a channel to a **column**: `x`, `y`, `color`, `size`, `shape`, `group`, `label`.
- `set`, inside a layer, holds **constants**: `{"color": "#d55e00", "size": 3, "opacity": 0.5}`.
  `"aes": {"color": "red"}` looks for a column called red. Points also take a `shape`: `"set": {"shape": "diamond"}`.
- `layers` are drawn in order, so the last one is on top. A layer can have its own `aes`.
- `scales` sets the axes. For an axis from zero, give both ends: `{"y": {"domain": [0, 100]}}`. Bars always start there.
