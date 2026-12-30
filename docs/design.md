# bplot design

Historical design agreed on 2026-12-24. This document records the original plan. Some goals and
implementation details have since changed. For example, bplot now supports [SQL joins](guide/sql.md).
The [principles](../.claude/skills/design-principles/SKILL.md) and
[goals](../.claude/skills/project-goals/SKILL.md) in use now are kept apart from it.
See [the architecture](architecture.md) for the current engine and [the guide](README.md) for CLI behavior.

`bplot` turns a small JSON spec and a data file into a good-looking plot. It is a single command-line
program written in Blood. Agents are the main users, and people can use it directly too.

## Goals

1. An agent that has read one short guide gets the plot it was asked for, usually on the first try.
2. When a spec is wrong, the error says what to change.
3. When a plot is drawn, the agent learns what is in it without looking at the image.
4. The default look is good enough to publish.
5. The same spec and data always give the same bytes.

**Not goals for now:** interactivity beyond [numbers under the pointer](#web-pages), 3D, networks, Sankey diagrams, maps, and data wrangling such as
joins and pivots.

## Principles

- **Meaning, not pixels.** The spec says "legend below". It never says "margin 42".
- **Nothing silent.** Unknown keys are errors. Dropped rows, guesses and defaults are reported.
- **One way to say each thing.** A column always goes in `aes`, and a constant always goes in `set`.
- **Refuse rather than fake.** An unsupported chart is an error that names the closest option.

## What we take from other tools

| From | What | Why |
|---|---|---|
| ggplot2 | Names and layers: `aes`, `geom`, `stat`, `position`, `facet`, `theme` | Models and people already know them |
| Vega-Lite | The spec is JSON | Easy to generate, validate and compare |
| Flint | Column meanings that drive parsing, order, format and color | Fixes wrong defaults at the source |
| ggsql | A single program with a built-in skill | No R, Python or Node to install |
| ggaction | Small named edits | Fewer mistakes when revising a plot |
| Observable Plot | Shortcuts built from the same parts | Quick to write, still adjustable |

Two things in ggplot2 we change on purpose:

- `aes(color = "blue")` treats "blue" as data. Here `aes` only accepts column names, and `set` only
  accepts constants.
- `geom_bar` and `geom_col` differ only in their stat. Here there is one `bar`. It counts rows when `y`
  is missing and uses `y` when it is there.

## The spec

```json
{
  "data": "visits.csv",
  "fields": {"month": "month", "change": {"type": "delta", "unit": "%"}},
  "aes": {"x": "month", "y": "change", "color": "city"},
  "layers": [
    {"geom": "line"},
    {"geom": "rule", "set": {"y": 0}}
  ],
  "facet": {"wrap": "region"},
  "labels": {"title": "Visits compared with last year"},
  "legend": "bottom"
}
```

Only `data`, `aes` and `layers` are required.

| Key | Meaning |
|---|---|
| `data` | Path to a CSV, TSV, JSON, Parquet or Arrow file, also compressed with gzip, or `-` for standard input |
| `query` | SQL to run on the data first. See [Joins and filters](#joins-and-filters) |
| `fields` | What columns mean, when the guess needs correcting |
| `aes` | Column for each channel: `x`, `y`, `color`, `size`, `shape`, `group`, `label` |
| `layers` | What to draw, bottom first. Each layer can have its own `aes`, `set`, `stat` and `position` |
| `scales` | For `x` and `y`: `type` (such as `log`), `domain`, `reverse`, `sort`. For `color`: `type`, `domain`, `reverse`, `values`. For `shape`: `values` |
| `facet` | `wrap` with one column and optionally `columns`, or `rows` and `cols`. `scales` gives panels their own ends |
| `labels` | `title`, `subtitle`, `caption`, and a name for any channel |
| `plots` | Several plots on one page instead of `aes` and `layers`. See [Figures](#figures) |
| `legend` | `right`, `bottom`, `top` or `none` |
| `theme` | `light` or `dark` |
| `size` | `small`, `medium`, `wide`, or a width and height. Chosen to fit names and panels if left out |

`lib/schema.blood` lists every key once. The reader, the JSON Schema and `bplot guide keys` all use it.

### Joins and filters

Shaping data is the agent's job, in whatever tool it likes. When it doesn't want another tool, `query`
runs standard SQL inside `bplot`, using Blood's own SQLite engine, `bsqlite`:

```json
{
  "data": {"visits": "visits.csv", "stores": "stores.csv"},
  "query": "SELECT v.month, s.region, sum(v.n) AS visits FROM visits v JOIN stores s ON s.id = v.store GROUP BY 1, 2",
  "aes": {"x": "month", "y": "visits", "color": "region"},
  "layers": [{"geom": "line"}]
}
```

- Each file becomes a table with the name given in `data`. A single file is a table called `data`.
- `aes` and `fields` refer to the columns the query returns.
- The files are loaded into memory and never changed. The query can't open other files.
- `bsqlite` supports joins, grouping, subqueries, window functions and `WITH`, but not recursive `WITH`,
  or `RIGHT`, `FULL` and `NATURAL` joins.
- A column is numeric when every value in it is a number. Numbers that would change, such as the zip code
  `01234`, stay text. Empty cells and words such as `NA` are `NULL`.
- The report lists the rows in each file next to the rows returned, because a join that loses or repeats
  rows is easy to miss.
- SQL errors use the same error format as the rest of `bplot`. `bsqlite` only says that a name wasn't
  found, so `bplot` works out which one and suggests the closest.
- A query can return millions of rows, but sorting is limited to 128 MB. Charts sort for themselves.
- `date('now')` is the real date, so only a query that uses it can give different plots on different days.

### Figures

A paper's figure is often several plots with letters, and lining them up by hand has to be done again after every
change. So one spec can hold them:

```json
{
  "data": "penguins.csv",
  "plots": [{"aes": {}, "layers": []}, {"aes": {}, "layers": []}, {"aes": {}, "layers": []}],
  "layout": ["aab", "ccc"],
  "size": "180mm"
}
```

- Each of `plots` is a spec without `theme`, `size` and what only a figure has. It takes `data`, `query`, `fields`,
  `scales.color`, `scales.shape` and `legend` from the figure if it has none. A `query` belongs to its data, so a plot with other
  data doesn't take it.
- `layout` is the notation of matplotlib's `subplot_mosaic` and of patchwork. The letters are the ones in the picture.
- `arrange` in `lib/layout.blood` measures what is around the panels of one plot, and `draw_arranged` draws it. A
  figure arranges each plot with the most space that its row and column need, until no plot needs more.
- A name has one color in all plots that color by a column of that name, and one shape in the same way. The first color
  column that several plots need a legend for gets one for the whole figure. It has the shapes too when they stand for the
  same column. A plot whose own `scales` give a name another color or shape keeps its legend, so that no legend is
  wrong about a plot. Color bars, sizes and shapes of another column stay with their plot.
- A figure's colors and shapes can be about names that some plots lack. Only a name that no plot has is a mistake.
- The report has one report for each plot, and all notes and warnings together, with places such as
  `plots[1].layers[0]`. A place in what the figure shares has no `plots` in front.
- Axes aren't shared: each plot has its own ends. `facet` with one scale is for comparing the same plot.

### One way in

- Flags become a spec that is read like a file, so both have the same checks. `PlotArgs.flags` in `cli/flags.blood` is
  the only list of what each flag stands for. The spec, the refusal of data flags for a spec, and the names in error
  messages follow from it. A test fails when a setting has no flag and isn't in its list of exceptions.
- `BinCount` and `Width` in `lib/limits.blood` have their limits in the type, so an unchecked number doesn't compile.
  Most other limits depend on the data and are checked with it.
- The random tests draw any figure, compare each point of a figure with the legends, and compare flags with their spec.

### Facts in titles

A title such as "Chairs bring in 39% of revenue" is what people remember, and it is where an agent has to type a
number by hand. In 22 figures from agent tests, titles, subtitles and captions held 163 numbers, and the report could
confirm 107. So the data can write them:

```json
{
  "facts": {"best": "SELECT product, revenue FROM plotted ORDER BY revenue DESC LIMIT 1"},
  "labels": {"title": "{best.product} earned the most: {best.revenue:,.0f}"}
}
```

- Each fact is one `SELECT` that returns one row. No rows, several rows and an empty value are errors.
- Facts see the files and, as `plotted`, the rows of `query`. All of them run on one database, so files load once.
- The report has the finished titles and the facts before rounding. `check --resolved` keeps the braces, so a spec can
  be drawn again with new data.
- A fact that no title uses is a warning, and so are braces without `facts`. In a spec with `facts`, `{{` is a brace.
- SQL takes a column with a few words among its numbers for text, so its `max` would be wrong. That is a warning, also
  for a `query` that calculates with, compares or sorts by such a column.
- Facts don't go in the label of a rule or note. Their place on the axis is a constant, so the words would move on
  with new data and the mark wouldn't.
- The library only fills in words. The caller runs the SQL, as with `query`.

### Layers in the first version

| Geom | Notes |
|---|---|
| `point` | Six shapes, from a column of names or fixed with `set` |
| `line` | One line per color or `group` |
| `bar` | Always starts at zero. `position`: `stack`, `dodge` or `fill` |
| `rule` | A reference line at a constant `x` or `y` |
| `text` | Labels from a column, or one note from `set`. After a `bar` or `tile` with nothing else, it shows their values. After a `line`, it names each line at its end |
| `tile` | A heatmap: a colored cell for each pair of names, dates or numbers. Counts rows without a `color` column. Uneven dates and numbers are cut into round bins when tiles count or average, and refused when they show single rows |
| `dash` | A short line at a value beside a name, for medians and targets |
| `band` | A shaded stretch of an axis, such as a period |
| `box` | The middle half of the values, the median, whiskers to 1.5 box lengths, and outliers |
| `density` | A smooth curve of how common values are. With names on one axis, a violin for each |
| `range` | A line from `low` to `high`, for error bars and schedules. Without those columns, the 95% confidence interval of a mean, or of a share for a column of 0 and 1. A shaded area when a `line` goes through it |
| `bracket` | A bracket over two groups with the p-value of their difference: Welch's t-test or Mann-Whitney, corrected with Holm's method for all comparisons in the layer. The axis grows to fit it. `set.label` writes a result from elsewhere. Warns when another column says that rows go in pairs |
| `trend` | A straight line fitted to points with a 95% band, or a smooth one with `"stat": "smooth"`. Both have a 95% band |

`set.color` on a layer means the color column doesn't apply to it, so the layer isn't split either. All
layers share one x, y, color and size scale.

`histogram` is a shortcut: `{"geom": "histogram", "bins": 30}` expands to a `bar` with a `bin` stat.
The resolved spec shows the expansion.

Several rows for one bar is an error unless the layer sets `stat` to `sum`, `mean` or `median`. Adding
them up silently is a common way to get a wrong chart. Means and medians can't be stacked.

The numbers behind the marks are in the report, each set once. Still missing are ranges drawn from `low` and `high`
columns, and points and tiles that only show names or dates. Long lines list their first, lowest, highest and last
value, and many tiles the lowest and highest five. Up to 30 points are listed with their names. More are summed up for
each color, shape and panel, because nobody quotes 300 points: the ends and median of both axes with Pearson's
correlation, or the quarters when they stand beside names. Means use Student's t, and shares
Wilson's method, which works for few rows and for shares near 0% or 100%. Quarters are worked out as R and NumPy do
by default, densities use Silverman's bandwidth, and smooth trends are
loess over the nearest 75% of the points, with the width of that window evened out so the line has no corners.
A density never spreads below zero when all values are zero or more.

A missing `y` leaves a gap in a line. The ends of a value axis never change what bars add up to: a bar
that doesn't fit is left out with a warning.

### Column meanings

| Meaning | Effect |
|---|---|
| `number` | Linear scale, rounded ticks |
| `count` | Whole-number ticks |
| `fraction`, `percent` | Shown with `%`. `fraction` is 0 to 1 and `percent` is 0 to 100 |
| `delta` | Signed labels, and diverging colors centered on zero |
| `rank` | 1 at the top |
| `duration` | Seconds, or text such as `5:30` and `1:06:28`. Ticks at whole minutes or hours |
| `year`, `month`, `weekday`, `date`, `datetime` | Parsed as time and kept in calendar order |
| `category` | Sorted by first appearance, or by number when all names are numbers. Categorical colors. Can have `levels` |
| `ordered` | Low to high, with colors from dark to light: `{"type": "ordered", "levels": ["low", "high"]}` |
| `id` | Never given a color scale or a sum |

`bplot` guesses a meaning for each column from its name and values. Every guess is reported, and
`fields` overrides it.

## Commands

| Command | Does |
|---|---|
| `bplot describe FILE` | Columns, guessed meanings, ranges, missing values, sample values |
| `bplot check SPEC` | Validates the spec against the data. `--resolved` prints it with every default filled in |
| `bplot draw SPEC -o plot.png` | Draws the plot and prints a report. The file ending picks PNG, SVG, PDF or a web page |
| `bplot show FILE` | Shows the plot in the terminal, as an image or with characters. Takes a spec, or the flags of `draw` |
| `bplot edit SPEC PATH=VALUE...` | Prints a changed spec, or writes it with `-w`. Paths look like those in errors. Refuses changes that make the spec wrong |
| `bplot view SPEC` | Opens a window that follows changes to the spec and its data, and returns once it is open. The report has the window's process id as `window` |
| `bplot guide [TOPIC]` | The agent guide, built in so it matches the installed version. Run `bplot guide --help` for the topic list |
| `bplot schema` | JSON Schema for the spec |

People can skip the spec:

```sh
bplot draw examples/penguins.csv --x flipper_length_mm --y body_mass_g --color species -o plot.png
```

Adding `--spec` prints the JSON instead of drawing. Adding `--save-spec plot.json` draws the chart
and writes a reusable spec, with each data path relative to the spec's folder.
It replaces an existing file only if that file is a valid spec.

Reports and errors are readable text in a terminal and JSON when piped or with `--json`. Exit codes:
`0` drawn, `1` problem in the spec or data, `2` wrong command-line use.

### Errors

Errors have a code and message, often with a location and suggested change. The reader collects
multiple problems in one pass. Later stages, like checking column names, need a valid spec first.

```json
{"ok": false, "errors": [{
  "code": "unknown_column",
  "at": "aes.y",
  "message": "no column `bodymass` in penguins.csv",
  "suggest": "body_mass"
}]}
```

Blood's generated JSON decoder stops at the first problem and doesn't list the valid choices. So we read
specs with our own reader, which walks the JSON once, collects every problem and adds suggestions. The
generated code only writes JSON: resolved specs, reports and errors.

A spec with mistakes in its keys is reported before its columns are checked, because the columns can't
be known yet.

### The report

```json
{"ok": true, "output": "plot.png",
 "rows": {"read": 344, "drawn": 342, "dropped": [{"count": 2, "why": "missing", "column": "body_mass"}]},
 "scales": {"x": {"type": "linear", "domain": [170, 235]}, "color": {"levels": ["Adelie", "Chinstrap", "Gentoo"]}},
 "guesses": [{"column": "species", "meaning": "category"}],
 "warnings": [{"code": "overplotting", "at": "layers[0]", "message": "31% of points have their center under another point", "suggest": "set `opacity` to 0.3 or `size` to 3 in the layer's `set`"}]}
```

Values the plot worked out, such as sums, means and bin counts, are listed under `layers` (30 at most),
because they aren't in the data the agent already has.

Choices that change what the picture means, such as spreading points sideways around a name, are listed
in `notes` with the way to turn them off.

Warnings: overplotting, words left out, crowded names, too many colors or bars, dropped rows, marks outside
the axes, notes on top of points or lines, and a line with several values at the same `x`. They are computed from the final geometry, so they describe
what was really drawn.

## How it works

```text
spec + data -> decode -> bind columns -> resolve defaults -> stats -> scales -> layout -> scene -> SVG
                                                                                           |-> PNG, PDF, web page
                                                                                           \-> report
```

- **Scene** is a short list of plain shapes: rectangles, circles, paths and text, all with final
  positions. SVG, PNG, PDF and the report all read it, so they always agree.
- **Scale transforms run before stats,** so bins on a log scale are even on the page.
- **Layout** measures titles, tick labels and legends first, then gives the rest to the panels. If tick
  labels don't fit, it uses fewer ticks, then rotates them.
- **Jitter** isn't random. It steps by the golden ratio, which covers the space evenly and always gives
  the same picture. It is on by default when many points share a name on an axis.

### Web pages

`-o plot.html` writes the SVG in a page with a short script. It shows the numbers of the mark under the pointer, or of
the nearest one, for points, bars and lines.

- **The picture is the same one.** Zooming and filtering would need axes and stats a second time, in JavaScript, and
  the two could disagree. So the script only looks up words that `bplot` wrote.
- **Hints are a list beside the shapes.** `Scene.hints` has a place and words for each mark, worked out only for a page.
  Shapes don't know their rows, so the other formats don't change, and a crowd drawn as one picture has hints too.
- **Numbers are in full,** because the plot already shows them rounded. A name from a `text` layer comes first, also when
  there was no room for it in the plot.
- **One file that loads nothing.** Words go into the page as JSON and are shown as text, never as HTML.
- A layer with more than 20,000 marks has no hints, and the report says so. Tiles, boxes, ranges and curves have none yet.

### Packages

| Package | Contents | Access |
|---|---|---|
| `bplot` | Everything from decoding to SVG, PNG, PDF and HTML bytes, as a library | None (`caps: []`) |
| `bplot_cli` | Arguments, files, terminal output | Files, arguments, standard streams, starting `bplot-view` |
| `bplot_view` | The window, as a program of its own called `bplot-view` | The same, and the graphics card through `ui` |

The window is a program and a project of its own, in `view/`, so that `bplot` needs no graphics libraries or C
code and draws on servers too.
It looks at the files about seven times a second and reads them once they stop changing. The picture is drawn
again at the size it has in the window, with two pixels per point, because `ui` can't say how dense the
screen is.

### In the terminal

`bplot show` sends the PNG with Kitty's graphics protocol to terminals known by name to support it. Asking the
terminal would find more of them, but means reading its answer from the keyboard, and waiting for those that never
answer. tmux and similar programs don't pass images on, so they get characters.

Characters read the same scene as the other formats. The axis text is 7.2 units wide for each letter, so a
character stands for 7.2×14.4 units and words fit as they do in a picture. A plot larger than the terminal is laid
out again in its size, not scaled down. The scene is drawn twice at 8×16 pixels for each character: once with only
bars, tiles and areas, which become blocks, and once with everything. Where the two differ is a mark, which becomes
braille dots. So what a bar covers stays hidden without tracking the order of shapes. Letters that aren't in the
bundled font are replaced, which also keeps control codes in the data away from the terminal.

`tui`, Blood's library for terminal apps, isn't used: it has no charts, and `show` prints once and ends.

The library takes bytes and returns bytes. That keeps output repeatable, makes tests simple, and leaves
a WebAssembly build open.

### Blood libraries we use

| Library | Use | Access |
|---|---|---|
| `csv` | Reading CSV and TSV | None |
| `arrow` | Reading Arrow and Feather files | None |
| `snappy`, `lz4` | Unpacking the pages of Parquet files | None |
| `std.json` | Spec, errors, report, and data with rows of objects | None |
| `std.cli` | Commands, flags and help | None |
| `color` | Parsing colors, and Oklab for palettes and contrast checks | None |
| `svg` | Its public path, stroke and fill functions draw our shapes for PNG | None |
| `image` | Writing the PNG file | None |
| `html` | Building web pages, with everything from the data escaped | None |
| `verify` | Property tests | Tests only |
| `bsqlite` | The `query` key | Clock, files, standard streams |
| `ui`, `ui.app` | The window of `bplot view` | C code for Wayland, X11, fonts and Vulkan, only in `bplot-view` |

Blood's `parquet` package adds up and compares columns but doesn't give their values, so `lib/parquet_file.blood` reads
the pages itself. It leaves out nested columns, and refuses Brotli. Typed values become the text a CSV file would have, so
everything after reading is the same for all formats.

`bsqlite` needs file and clock access, so it goes in `bplot_cli` and the library stays free of both.
I found no statistics library, so means, medians, bins and later smoothing are ours to write.

### Blood features we rely on

| Feature | Use |
|---|---|
| Enums and exhaustive `match` | Adding a geom, scale or meaning fails to compile until every case is handled |
| `@derive(cli.Command)` | Command-line parsing and help |
| `@derive(std.Json)` | Writing specs, reports and errors |
| `cli.Value.choices` | The names in errors, the schema and the guide come from the same enums as the parser |
| `needs` and `caps` | The compiler enforces that the library has no file or clock access |
| Property tests | Rules that must hold for any data |

## The look

- Two themes, `light` and `dark`: a quiet grid, no box around panels, clear text sizes. `lib/look.blood` holds
  every color that doesn't come from the spec, so a new theme is one more case there.
- The dark theme has its own colors with the same hues, chosen by searching for the six that stay furthest apart
  for color-blind readers on its background. Names of lines and numbers on bars are checked for contrast.
- `ink` is a color name for the theme's words, so a spec works in both themes. A chosen color that almost
  disappears into the background is a warning.
- A number format belongs to a column in `fields`, not to an axis, so axes, marks and legends can't disagree. It has
  the syntax of Python and D3, which models already know, in braces so that words can go around it.
- Lines are dashed or not. Names that are dashed go in `scales.color`, so the legend shows them without a channel and
  a legend of their own.
- Shapes are a channel, because they can show a second column. All six have the same area, so none looks more
  important. With the same column as `color` there is one legend, with colored shapes. More than six names repeat
  shapes, with a warning. `scales.shape.values` chooses the shape of a name. The others get the shapes that are left
  instead of their usual ones, because with only six a chosen shape would often be taken twice.
- Panels with `free` scales each show their own numbers, and the report lists the ends of each. Names stay shared.
- A theme has five parts: `base`, `paper`, `ink`, `grid` and `colors`. The rest are shades between `paper` and `ink`,
  so a theme can't end up with, say, an axis that suits another background. A theme file holds the same parts. The
  caller reads it, like the data, and puts its parts in the spec before drawing.
- A spec can name another palette or list its own colors (`scales.color.palette`). The part of a smooth palette
  that would vanish into the background is left out, by contrast. A spec's own colors are never changed, only
  checked: against the background, and against each other with usual sight and red-green color blindness.
- Categorical colors: Okabe-Ito, chosen for color-blind readers. Sequential: viridis. Diverging: blue
  to orange through a neutral middle.
- More than eight categories is a warning that suggests facets or grouping the rest as "other".
- Axis titles come from column names, cleaned up: `body_mass` becomes "Body mass".

## Text

Text is the hardest part, because layout needs to know how wide it is.

- **One bundled font: OpenMono Nerd,** under the SIL Open Font License. `tools/bake_font.py` turns its regular
  and bold weights into tables of character widths and outlines in `lib/font_data.blood`. `bplot` never reads a font file, and PNG text looks the same everywhere.
- **Crowds are pictures.** More than 5,000 circles or rectangles in a row become one PNG inside the SVG. A
  million points take 0.6 MB instead of 74 MB. The report says so. Lines and text are always shapes.
- **SVG text stays text,** so it can be selected and edited. The SVG names OpenMono Nerd with monospace fallbacks, and
  layout leaves some slack in case the viewer uses another one.
- **PDF** has one page with real shapes and text. `font_file.blood` turns the baked outlines of the characters in use
  back into a TrueType font, since many journals refuse Type 3 fonts, which would be simpler. Blood's `pdf` package
  reads and joins files but doesn't draw. The file has no dates, so the same plot always makes the same bytes.
- **Sizes on paper** only change what a scene unit is worth: 7/12 of a point instead of 3/4, so the 12 units of axis
  text make 7 points. Layout doesn't know about it. SVG gets its size in mm, and PNG 300 dpi and a note of it.
  `--dpi` changes only that, so it is a flag: a spec says what a plot is, not how sharp one file of it is.
- **PNG shapes** are drawn with the `svg` package's fill and stroke functions. We clip lines at the panel
  edge ourselves, because it doesn't. It has no dashed lines either, so we cut those into pieces.
- **Not at first:** kerning, and scripts that need shaping, such as Arabic and Hindi. Characters missing
  from the font are reported as a warning.

## Testing

- **Unit tests** beside the code.
- **Property tests:** every mark is inside its panel, bars start at zero, stacked parts add up to the
  total, ticks are in order and inside the axis, and rows drawn plus rows dropped equals rows read.
- **SQL answers:** a few hundred queries, compared with the answers real SQLite gives. They are saved in
  `cli/sqlite_answers.json`, so the tests don't need SQLite.
- **Reference plots:** the guide's recipes, drawn and compared exactly with the SVGs and PNGs in `examples/`.
  Someone looks at each picture that changes.
- **Problems:** a test fails when a problem code isn't named in any test. Each push tries 8 random cases of every
  property test, and the `random` workflow tries 300 new ones every week.
- **Agent tests:** about 50 real requests over 10 datasets, given to several models with only the guide.
  We measure correct on the first try, correct after one fix, and tokens used. We run the same requests
  with Vega-Lite and ggsql to see whether `bplot` is really better.

The agent tests decide design arguments. If models keep getting a key wrong, we change the key.

## Plan

| Step | Result |
|---|---|
| 0. Risks (done) | JSON layers, and text drawn to PNG |
| 1. One plot, end to end (done) | CSV to a finished scatter plot in PNG and SVG, with `describe`, `check` and the report |
| 2. First version (done) | Lines, bars, histograms, rules, text, facets, legends, `guide`, `schema`, skill file |
| 3. Data (done) | The `query` key, with one or more files |
| 4. Agent tests | `edit`, and 50 requests with agents looking at their PNGs, and fixes from what they show (done with one model). Point shapes, missed in the last 20, came later |
| 5. Spread and trends (done) | Boxes, densities, violins, trends, durations |
| 6. More | Dark theme, live window, palettes and themes, Parquet, Arrow and JSON (built), WebAssembly. An MCP server only if `bplot` is needed in apps without a terminal |

## Risks

- **Blood is pre-alpha.** We pin the compiler version and keep dependencies few.
- **`bplot` is locked to the packages of Blood 0.0.28.** 0.0.20 can't compile it: `@derive(std.Json)` refused
  some layer types that have default settings.
- **`ui` can't use a wgpu-native in a home folder as a downloaded package.** Blood refuses headers from there
  ([2922](https://github.com/anomalyco/blood/issues/2922)). `tools/view.sh` puts a copy of the locked version in the
  window's workspace instead, and changes only where it gets `color` from. Once that is fixed, `view/package.blood`
  can name it as `source: .Blood`, and `tools/ui` can go.
- **Models don't know `bplot`.** In a 2026 study, a chart language the models had never seen failed every
  time without documentation. The guide and skill are part of the first version for that reason.
- **Guessing meanings can be wrong.** Every guess is reported and can be overridden.

## Decisions

1. **JSON only for specs.** A second syntax would be nicer for people, but it doubles what agents and
   docs must cover. The command-line flags cover quick use.
2. **No data language of our own.** Joins and filters are the agent's job. It can use its own tools, or
   standard SQL through `query`. Our own syntax would be one more thing to learn.
3. **PNG from the first plot.** Agents can look at what they made. The report stays the source for exact
   numbers, because models misread values from images.

## References

- Wickham, [A Layered Grammar of Graphics](https://vita.had.co.nz/papers/layered-grammar.html) (2010)
- Han, McNutt, Isaacs, [Where LLMs Fail with Visualization DSLs](https://arxiv.org/abs/2610.01873) (2026)
- [Flint](https://github.com/microsoft/flint-chart) and its [paper](https://arxiv.org/abs/2607.20775) (2026)
- [ggsql](https://github.com/posit-dev/ggsql)
- Jeon, Seo, [ggaction: A Grammar of Graphical Actions](https://arxiv.org/abs/2609.14353) (2026)
- Lu and others, [Beyond Pixels](https://arxiv.org/abs/2604.21134), on agents misreading charts (2026)
- [Vega-Lite](https://idl.uw.edu/papers/vega-lite) and [Observable Plot](https://observablehq.com/plot/what-is-plot)
