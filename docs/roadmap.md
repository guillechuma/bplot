# bplot roadmap

| Version | Focus | Status |
| --- | --- | --- |
| 0.4.1 | Correct units, medians and paired tests, `corr` in SQL | Released |
| 0.5.0 | Files larger than memory, then scientific figures | Released |
| 0.5.1 | Fixes for names beside curves, and for memory on log axes | Finished |

The [principles](../.claude/skills/design-principles/SKILL.md) and [goals](../.claude/skills/project-goals/SKILL.md)
decide what is in it. The [guide](README.md) describes what works today.

## 0.5.0

Someone can plot a 20 GB CSV on a laptop without asking for anything special. The picture and the report are the same
bytes as if the file had been read whole. Then come the figures that scientists can't make with bplot yet.

Each step is finished on its own, with tests, planted bugs and docs, so the release can be tagged after any of them.
A figure that takes too long moves to the next version.

- [x] **1. Pipes.** `bplot draw - --x a` plots data from standard input. More than 4 GB there says so. No false
  `all_zero` warning for the `0 AS zero` column that the guide recommends.
- [x] **2. Streaming.** Histograms, counted bars, sums, means, straight trends, and tiles and hexbins that count or average, from
  CSV and TSV work. Small multiples of all of them work too, and so do log axes, `domain`,
  dates in histograms, trends and tiles, `fields`, and figures.
- [x] **3. Less memory for the rest.** Medians, boxes, densities, points and lines need every value. Keep only the
  columns that a plot uses, as numbers, instead of the file and the place of every cell. CSV files, also with
  gzip, Parquet and Arrow. What step 2 made for CSV also works with Parquet, one group of rows at a time.
- [x] **4. Scientific notation** in `format`, such as `{.2e}`. Recipes for stem plots, x and y errors, volcano plots and
  Bland–Altman plots, which mostly need no new feature.
- [x] **5. Density of paired points,** as `contour` with `"stat": "density"`. A line always stands for the share of the
  points inside it, never for a density, and the report counts them.
- [x] **6. Ellipses,** for the data or for the mean. The report always says which.
- [x] **7. Quiver,** as `arrow`. A reference arrow says how long a unit is. Arrows point the right way on reversed axes.
- [x] **8. Square root and logit axes,** as `"type": "sqrt"` and `"type": "logit"`.

### How streaming works

A reducer in `lib/` gets a file in pieces. For numbers there are two passes. The first finds what a whole column decides:
its type, its ends, whether it holds whole numbers, and how many rows it has. The other keeps one row for each bin or name, and how many rows
it stands for. Binding, layout, legends, reports and renderers then work as they do now.

- No new flag or spec key. A chart that can be reduced is, and any other takes the usual way.
- `lib/` still only gets bytes. `cli/` opens the file and hands over the pieces.
- An axis has numbers or times, which the first cell decides. A time that is written back has to be read as exactly the same one.
- A type or order in `fields` decides alone what a column is, so each cell is read on its own. Months and weekdays
  have one place each, however they are written. `display_unit` takes the usual way, because a sum of converted
  numbers isn't exactly the converted sum.
- Dates to tidy, decimal commas, units in cells and words among numbers take the usual way.
- Sums are added in the order of the rows, with what rounding lost, as `Tally.add` does. Two ways to write one place, such as
  `1` and `1.0`, would mix the order, so such a file takes the usual way.
- A trend gets another pass for its residuals. Running covariances lose small ones: on a steep line, a prototype gave a
  residual error 60 times too large. Its sums keep twice the digits, counted from the first point, so they need neither
  sorting nor a pass for the mean. A file read whole uses the same code.
- Tiles have no rules of their own for where a grid goes. The usual code chooses it from the rows with the numbers that
  decide it, and has to put every row that is left on the same tile again. With names, up to 1,000 ways to write numbers or
  20,000 ways to write times on both axes, counts need one pass, and so do sums if no two pairs of cells share a tile.
- An axis that is binned, fitted or measured has a gate for the numbers that it draws. Rows with others are kept apart by the reason why they are dropped, and
  still say what their column is.
- A file is split into cells once for all plots of a figure that use it. One after another, twelve histograms of a file
  with 100 columns took 2.3 times as long as reading it whole. Now they take 0.44 times as long. If one plot turns out to
  need the whole file, all of them are drawn from that, so they always show the same data. That costs what was read before:
  figures that give up at the end took 1.2 to 1.7 times as long, and 2 to 3 times if the file's last row is damaged.
- A plot that needs every value keeps the cells of each column whose name is any text in its spec, so a new spec key can't
  be forgotten. Code that goes through all columns, as the search for paired subjects does, has to be in
  `Spec.needs_all_columns`. Anything odd in the file has it read whole, which says what is wrong. Box plots take 0.45 times the
  memory with 3 columns and 0.05 times with 101.
- A gzip file is unpacked again for each pass, by a task that sends pieces of 1 MB in order. Without that task, a histogram
  of 21 columns took 1.6 times as long as reading it whole. With it, 1.2 times, and a trend 1.1 times. Other charts
  take less time than before. With a single CPU, those two take 1.7 times as long. Where no thread can start, it is read whole.
- From 520,000 rows, a histogram always asks for 60 bins before rounding their width, so it needs no sorting.

### Checks

| Check | Bar |
| --- | --- |
| Random files in tiny pieces, reduced and read whole | The same report and PNG bytes, with enough of each kind of chart that really were reduced |
| 100 million rows: 256 bins, 100 counted groups, 100 means, one trend | Below 64 MiB |
| 1, 10 and 100 million rows | The same memory within 10% |
| [`tools/bench.py`](../tools/bench.py), with a large histogram added | No case more than 20% slower or 10% bigger |
| Statistics of new figures | The same as R or SciPy |
| New kinds of charts | Agents with only the guide draw them, with `tools/first_try.py` |

A chart that quietly wasn't reduced fails the first check. Its picture is right, and only its memory shows it.

On an i7-12700 with files in memory, a prototype of step 2 drew 100 million rows in 6.4 s and 18 MiB. Version 0.4.1
takes 18.5 s and 7,588 MiB for the same bytes.

## Not planned

Live windows, sampling keys, flags for memory or execution, external sorting, polar and ternary axes, streamlines,
regression diagnostics and Kaplan–Meier. Each needs a real request first. Live windows also need a change of goals.
