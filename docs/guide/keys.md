<!-- Written by tools/update_guide.sh from bplot guide keys. Change cli/guide.blood instead. -->

# Every key in a spec

Keys in **bold** are required. Anything not listed here is an error.

## The spec

- **`data`**: Path to a CSV, TSV, JSON, Parquet or Arrow file, also compressed with gzip, relative to the spec. `-` is standard input. With `query`, it can name several: `{"visits": "visits.csv", "stores": "stores.csv"}`
- `query`: One SQLite `SELECT` that makes the rows to plot. A single file is the table `data`
- `facts`: Numbers and names for the titles, each from a `SELECT` that returns one row: `{"top": "SELECT max(revenue) FROM data"}`. Write `{top}` or `{top:,.1f}` in `labels.title`, `subtitle` or `caption`. The rows that `query` returns are the table `plotted`
- `aes`: Which column each channel shows, for all layers. Not needed when each layer has its own
- **`layers`**: What to draw, bottom first
- `fields`: What columns mean, when the guess is wrong. A meaning, or an object
- `scales`: Changes to the axes, colors and shapes
- `aspect`: Panel width divided by panel height
- `facet`: Repeat the plot for each value of a column
- `labels`: Titles. Axis titles come from column names if left out
- `legend`: Where the legend goes. One of `right`, `bottom`, `top`, `none`
- `theme`: The background, with colors that suit it: `light`, `dark`, `print`, `minimal`, `tokyo-night`, the path of a theme file, or an object. `bplot guide themes` says what each is for
- `size`: `small` (480×360), `medium` (720×480), `wide` (960×480) or `[width, height]` in pixels. For print, a width such as `"85mm"`, or `["85mm", "60mm"]` (`cm` and `in` work too): text is then 7 points and PNGs have 300 dpi. Chosen to fit if left out

## A spec for a figure, which has `plots`

- `data`: The file or files of the plots that have no `data` of their own
- `query`: The `SELECT` for the plots that have no `query` or `data` of their own
- `facts`: Numbers and names for the figure's titles, as in a spec
- **`plots`**: The plots in order: the first is `a`, the second `b`, and so on. At most 12
- `layout`: Where the plots go: a text for each row with the letter of each plot. In `["aab", "ccc"]`, `a` is twice as wide as `b`, and `c` is below both. `.` leaves a place empty. Two beside each other if left out
- `letters`: How the plots are named in the picture. `lower` if left out. One of `lower`, `upper`, `none`
- `fields`: What columns mean, for all plots that have them
- `scales`: The colors and shapes, for all plots that have the names
- `labels`: Titles of the whole figure
- `legend`: Where legends go. Colors that several plots share have one for the whole figure. One of `right`, `bottom`, `top`, `none`
- `theme`: The background and colors of the whole figure, as in a spec
- `size`: The size of the whole figure, as in a spec. For two columns of a journal, about `"180mm"`

## Each of `plots`

- `data`: Another file than the figure's
- `query`: Another `SELECT` than the figure's
- `facts`: Numbers and names for this plot's titles
- `aes`: Which column each channel shows, for all layers. Not needed when each layer has its own
- **`layers`**: What to draw, bottom first
- `fields`: What columns mean, on top of the figure's
- `scales`: Changes to the axes, colors and shapes
- `aspect`: Panel width divided by panel height
- `facet`: Repeat the plot for each value of a column
- `labels`: The plot's own titles
- `legend`: A legend for this plot alone, or `none`. One of `right`, `bottom`, `top`, `none`

## `labels` of a figure

- `title`: Above all plots
- `subtitle`: Below the title
- `caption`: Small, at the bottom, such as the source

## `scales` of a figure

- `color`: The colors
- `shape`: The shapes of points

## `aes`, in the spec or a layer

- `x`: Column for the x axis
- `y`: Column for the y axis
- `color`: Column for color. Names also split lines and bars
- `size`: Number column for the area of points
- `shape`: Column of names for the shape of points. With the same column as `color`, the plot also works without color
- `group`: Column that splits lines without coloring them
- `label`: Column with the words for `text`
- `low`: Column with the low end of each `range`
- `high`: Column with the high end of each `range`
- `u`: Number column: how far each `arrow` goes toward larger x
- `v`: Number column: how far each `arrow` goes toward larger y

## Each of `layers`

- **`geom`**: The kind of mark. One of `contour`, `arrow`, `ellipse`, `hexbin`, `ridgeline`, `qq`, `ecdf`, `step`, `point`, `line`, `bar`, `histogram`, `rule`, `text`, `tile`, `bracket`, `dash`, `band`, `box`, `density`, `trend`, `range`
- `aes`: Columns for this layer only, on top of the plot's `aes`
- `set`: Constants for this layer
- `stat`: What to work out before drawing. One of `identity`, `count`, `sum`, `mean`, `median`, `bin`, `quartiles`, `density`, `normal`, `linear`, `smooth`, `welch`, `mann_whitney`, `paired_t`
- `position`: What to do with marks in the same place. One of `identity`, `jitter`, `stack`, `dodge`, `fill`
- `bins`: How many equal bins, for a histogram. A value on an edge is in the bin that starts there. For a `tile`, the most bins along each axis of numbers or dates
- `bin_width`: Width of each bin instead, in the column's units: days for dates, seconds for durations. Not on `log`, `sqrt` and `logit` axes
- `confidence`: Two-sided confidence level for mean ranges and trends, default 0.95
- `paired_by`: Subject identifier for a paired t-test on a bracket
- `bootstrap`: Number of deterministic percentile bootstrap resamples for a mean range (at least 100)
- `weight`: Nonnegative weights for a sum, mean, median or mean range
- `missing`: Use drop to remove incomplete rows, error to refuse them or gap for breaks in lines. One of `drop`, `error`, `gap`
- `shares`: For a `contour` with the `density` stat: how much of the points each line holds, such as `[0.5, 0.95]`. Left out, 0.25, 0.5 and 0.75. For an `ellipse`: the share of the points of a normal cloud that each holds, 0.95 if left out
- `bands`: Number of color bands divided by contour lines, from 2 to 100
- `filled`: Fill the bands between contour levels
- `bandwidth`: How smooth a `density` is, in the column's units: days for dates, seconds for durations. On `log`, `symlog`, `sqrt` and `logit` axes, in steps of the axis, such as 0.3 of a power of ten. Smaller shows more detail
- `pairs`: Which groups each `bracket` compares: `[["Control", "Drug A"], ["Control", "Drug B"]]`. All pairs if left out, for up to 4 groups

## `set`, in a layer

- `color`: A color, such as `#0072b2` or `steelblue`, or `ink` for the color of the theme's words
- `size`: Pixels: a point's diameter, a line's width or a text's height
- `shape`: The shape of every `point` in the layer. One of `circle`, `triangle`, `square`, `cross`, `diamond`, `plus`
- `opacity`: From 0 to 1
- `x`: A place on the x axis, for `rule` and `text`. For `band`, both ends: `[10, 20]`
- `y`: The same for the y axis
- `label`: Words, for `rule`, `band` and `text`. On a `bracket`, a result from elsewhere instead of a test
- `side`: Where `text` goes, seen from what it labels. Chosen to fit if left out. One of `above`, `below`, `left`, `right`, `center`
- `panel`: The panel for a `text` with its own `x` and `y`, by the name above it, or `row, column` with `rows` and `cols`. The first one if left out
- `dashed`: Whether a `line`, `trend` or `rule` is dashed
- `stars`: Whether a `bracket` shows `*` for p below 0.05, `**` for 0.01, `***` for 0.001 and `ns` instead of the p-value

## Each of `fields`, by column name

- `type`: What the column means. One of `number`, `count`, `fraction`, `percent`, `delta`, `duration`, `year`, `rank`, `date`, `datetime`, `month`, `weekday`, `category`, `ordered`, `id`
- `unit`: Source unit of numeric values, also used in titles
- `display_unit`: Convert numbers or deltas to this unit, or auto
- `levels`: All the names, in order, for `ordered` and `category`
- `format`: How its numbers are written on axes, marks and legends: `€{,.0f}`, `{.1f} km`, `{.0%}` for 0.15 as 15%, `{.1s}` for 1.5M, or `{.2e}` for 1.50×10⁶

## `scales`

- `x`: The x axis
- `y`: The y axis
- `color`: The colors
- `shape`: The shapes of points

## `scales.x` and `scales.y`

- `type`: Follows from the column if left out. The usual reason to set it is `log`. `sqrt` suits counts, `logit` shares between 0 and 1, and `symlog` numbers on both sides of zero. One of `linear`, `log`, `symlog`, `sqrt`, `logit`, `time`, `category`
- `domain`: The two ends, smaller first. Dates are text: `["2024-01-01", "2024-12-31"]`
- `reverse`: Swap the two ends
- `sort`: Order names by their value on the other axis: what a layer shows for each, such as the total of a bar or the median of a `box`. One of `ascending`, `descending`
- `ticks`: Where the labels go, such as `[0, 2, 4, 8]` or `["2024-01-01", "2024-07-01"]`. Round numbers if left out, and none with `[]`
- `secondary_unit`: Equivalent top or right axis in another unit
- `signs`: `false` hides minus and plus signs, for plots with two sides such as a population pyramid

## `scales.color`

- `type`: For a number column. One of `linear`, `log`
- `domain`: The two ends, for a number column
- `reverse`: Swap light and dark
- `palette`: Other colors than the usual ones: `okabe-ito`, `tol-bright`, `tol-muted`, `viridis`, `cividis`, `magma`, `blues`, `greens`, `vik`, `rdbu`, or a list such as `["#0072b2", "#e69f00"]`. `bplot guide themes` says what each is for
- `values`: A color for each name: `{"yes": "#0072b2"}`. Names left out get theirs from the palette
- `dashed`: The names whose lines are dashed: `["Budget"]`

## `scales.shape`

- `values`: A shape for each name: `{"yes": "diamond"}`. It can be `circle`, `triangle`, `square`, `cross`, `diamond`, `plus`. Names left out get the shapes that are left, in this order

## `facet`

- `wrap`: One panel for each value, in rows that wrap
- `columns`: Panels in each row, with `wrap`
- `rows`: One row of panels for each value
- `cols`: One column of panels for each value
- `scales`: `free` gives every panel its own ends on both axes, and `free_x` or `free_y` on one. `shared` if left out, which lets readers compare panels. One of `shared`, `free`, `free_x`, `free_y`

## `labels`

- `title`: Above the plot. `\n` starts a new line, here and in the other two
- `subtitle`: Below the title
- `caption`: Small, at the bottom, such as the source
- `x`: Title of the x axis
- `y`: Title of the y axis
- `color`: Title of the color legend
- `size`: Title of the size legend
- `shape`: Title of the shape legend, when it isn't the same as the color legend
- `arrow`: Title of the reference arrow, which says how long an `arrow` is

## `theme`, when it is an object, and theme files

- `base`: The theme to start from, or a theme file. `light` if left out
- `paper`: The background
- `ink`: The words. The softer words, the grid and the axes get shades between `paper` and `ink`
- `grid`: The grid, or `none`
- `colors`: The colors of names, in order, at most 12. The first is also the color of plain marks

## What goes with what

| Geom | `aes` | `set` | `stat` | `position` |
|---|---|---|---|---|
| `point` | `x`, `y`, `color`, `size`, `shape` | `color`, `size`, `shape`, `opacity` | `identity`, `count`, `sum`, `mean`, `median` | `identity`, `jitter`, `dodge` |
| `line` | `x`, `y`, `color`, `group` | `color`, `size`, `opacity`, `dashed` | `identity`, `count`, `sum`, `mean`, `median` | `identity` |
| `bar` | `x`, `y`, `color` | `color`, `opacity` | `identity`, `count`, `sum`, `mean`, `median`, `bin` | `stack`, `dodge`, `fill` |
| `rule` |  | `color`, `size`, `opacity`, `x`, `y`, `label`, `dashed` | `identity` | `identity` |
| `text` | `x`, `y`, `color`, `label` | `color`, `size`, `opacity`, `x`, `y`, `label`, `side`, `panel` | `identity`, `count`, `sum`, `mean`, `median` | `identity`, `stack`, `dodge`, `fill` |
| `tile` | `x`, `y`, `color` | `opacity` | `identity`, `count`, `sum`, `mean`, `median` | `identity` |
| `dash` | `x`, `y`, `color` | `color`, `size`, `opacity` | `identity`, `count`, `sum`, `mean`, `median` | `identity`, `dodge` |
| `band` |  | `color`, `opacity`, `x`, `y`, `label` | `identity` | `identity` |
| `box` | `x`, `y`, `color` | `color`, `opacity` | `quartiles` | `dodge` |
| `density` | `x`, `y`, `color` | `color`, `opacity` | `density` | `identity` |
| `trend` | `x`, `y`, `color`, `group` | `color`, `size`, `opacity`, `dashed` | `linear`, `smooth` | `identity` |
| `range` | `x`, `y`, `color`, `low`, `high` | `color`, `size`, `opacity` | `identity`, `mean` | `identity`, `dodge` |
| `bracket` | `x`, `y`, `color` | `color`, `size`, `opacity`, `label`, `stars` | `welch`, `mann_whitney`, `paired_t`, `identity` | `identity` |
| `step` | `x`, `y`, `color`, `group` | `color`, `size`, `opacity`, `dashed` | `identity`, `mean`, `median`, `sum` | `identity` |
| `ecdf` | `x`, `color`, `group` | `color`, `size`, `opacity`, `dashed` | `identity` | `identity` |
| `qq` | `y`, `color` | `color`, `size`, `opacity`, `shape` | `identity` | `identity` |
| `ridgeline` | `x`, `y`, `color` | `color`, `opacity` | `density` | `identity` |
| `hexbin` | `x`, `y`, `color` | `opacity` | `count`, `mean`, `median`, `sum` | `identity` |
| `contour` | `x`, `y`, `color` | `color`, `size`, `opacity` | `identity`, `density` | `identity` |
| `ellipse` | `x`, `y`, `color`, `group` | `color`, `size`, `opacity`, `dashed` | `normal`, `mean` | `identity` |
| `arrow` | `x`, `y`, `color`, `u`, `v` | `color`, `size`, `opacity` | `identity` | `identity` |

`histogram` takes the same `aes`, `set` and `position` as `bar`, plus `bins` or `bin_width`.
