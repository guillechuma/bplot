---
name: bplot
description: Recommend and draw plots and charts (scatter, bubble, line, bar, histogram, boxplot, violin, density, trend line, heatmap, 2D histogram, error bars and confidence intervals, p-value brackets between groups, forest plot, schedule or Gantt chart, small multiples, figures of several plots), light or dark, as PNG, SVG, PDF or a web page with tooltips from a CSV, TSV, JSON, Parquet or Arrow (Feather) file (also .gz) with the bplot command. Use when asked to plot, chart, graph or visualize data in a file, or to make a figure for a report, paper, journal or slide.
---

# bplot

1. Start with `bplot guide quick`. Use `bplot guide charts` to choose a geometry, `stats` for aggregation or intervals, `style` for labels and scales, `themes` for backgrounds and color palettes, and `sql` for joins.
2. Run `bplot describe FILE`. Verify inferred column meanings against the question. Check `warnings` after SQL queries, especially `text_in_numbers`.
   - For suggestions, run `bplot suggest FILE --x COLUMN [--y COLUMN] --json`. Compare `recommended` and `alternatives`.
   - Get the response schema with `bplot schema --suggest`. Branch on `id`, `reason_code` and warning codes. Read `evidence` alongside the profiles.
   - Only connect known subjects with `--group`. On `missing_group`, leave observations unconnected unless IDs are supplied or the user requests filtering.
   - Pass the chosen `spec` as JSON to `bplot check -` from the same directory. Check that `rows.drawn` equals `complete`.
   - To save the top choice elsewhere, use `--save-spec plot.json` without `--spec`. For an alternative, select by ID and pass its `spec` to `bplot draw - -o plot.png`. See `bplot guide quick` for an example.
3. Draw with `bplot draw plot.json -o plot.png`. When starting from flags, add `--save-spec plot.json` for a chart the user can revise. For a paper, set `"size": "85mm"` and write a `.pdf`, or a `.png` with `--dpi 600` if the journal asks for that. For someone who will open it in a browser, also write a `.html`, which shows numbers under the pointer. For several plots on one page, write one spec with `plots`, as `bplot guide figures` shows, instead of joining images.
4. When a title, subtitle or caption quotes a number from the data, don't type it. Let `facts` fill it in, as `bplot guide sql` shows.
5. Inspect the image and compare rows read with rows drawn. For figures, use `plots` for individual counts because the total counts repeated panels. Read warnings and notes; fix or explain omissions that affect the result. See `bplot guide reports` to interpret them.

When a person wants a quick look in their own terminal, tell them the `bplot show` command to run, with the same flags or spec. For scripts or agents, add `--style characters` to pipe plain text without a terminal.

`bplot guide recipes` has complete specs to adapt, and `bplot guide keys` lists every key.

## Measurements

Use `bplot guide units` for supported symbols. Check inferred units with
`describe`, declare the source in `fields.<column>.unit` and request conversion
in `display_unit`. For example, `--y-unit ms --y-display-unit s` converts
milliseconds to seconds. Set limits and reference marks in the display unit.

## Choosing a scientific chart

- Use `ecdf` with x for cumulative probabilities, `qq` with y for normal quantiles,
  `ridgeline` for numeric x by category y and `step` for values held between observations.
- For a volcano plot, a Bland–Altman plot, error bars in both directions or a stem plot, start from the
  recipes `volcano`, `agreement`, `both-errors` and `stems`.
- Use `hexbin` for dense point clouds. Use `contour` with x, y and numeric color
  for a sampled grid. Set `filled` to shade bands.
- To show where points of two numbers are common, use `contour` with `"stat": "density"` after `point`. Each
  line holds a share of the points. Name the shares in the caption.
- An `ellipse` is for 95% of the points, or with `"stat": "mean"` for the mean. Say in the caption which one it is.
- For wind, currents or other directions, use `arrow` with `u` and `v`, the amounts toward larger x and y.
- Use `paired_by` with a subject ID for repeated measurements. Check the returned
  differences, degrees of freedom and adjusted p-values. State the method in the caption.
- A mean range accepts `confidence` and either `bootstrap` or `weight`. Use
  `missing: "error"` on a layer when missing values must stop the analysis.
- For signed orders of magnitude choose `symlog`, for counts with a few large ones `sqrt`, and for shares near 0 or 1 `logit`. Use `secondary_unit` on a scale
  for an equivalent measurement. Plot-level `aspect` is panel width divided by height.
