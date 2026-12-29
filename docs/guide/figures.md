<!-- Written by tools/update_guide.sh from bplot guide figures. Change cli/guide.blood instead. -->

## Several plots on one page

A spec with `plots` is a figure. Each plot has its own `aes` and `layers`, and what they have in common goes beside
`plots`:

    {"data": "penguins.csv",
     "plots": [
       {"aes": {"x": "flipper_length_mm", "y": "body_mass_g", "color": "species"}, "layers": [{"geom": "point"}]},
       {"aes": {"x": "species", "y": "body_mass_g"}, "layers": [{"geom": "box"}]},
       {"aes": {"x": "bill_length_mm", "color": "species"}, "layers": [{"geom": "density"}],
        "labels": {"title": "Bill length"}}],
     "layout": ["aab", "ccc"],
     "size": "180mm"}

- The first plot is `a`, the second `b`, and so on. **`layout`** has a text for each row with the letters of its
  plots: here `a` is twice as wide as `b`, and `c` is below both. `.` leaves a place empty. Left out, two plots are
  beside each other, or below each other on a page for one column.
- bplot lines up the panels and writes the letters. `"letters": "upper"` writes A, B, C, and `"none"` none.
- **Data**: a plot can have its own `data` and `query`. Otherwise it uses the figure's.
- **Colors and shapes**: a name has the same color in every plot with that color column, and the same shape in every plot
  with that shape column. One legend explains the colors for all of them, with the shapes when both are the same column.
  `scales.color` and `scales.shape` beside `plots` are for the whole figure, and plots without those names ignore them.
  Inside a plot they replace the figure's. When that gives a name another color or shape there, the plot gets a legend of its own.
  A plot with its own `legend` keeps it.
- `theme` and `size` are for the whole figure, and `labels` beside `plots` can have a `title`, `subtitle` and
  `caption`. A paper usually wants no title there. The height follows from the plots if `size` is only a width.
- The figure's `rows` sums observations across panels. Three panels showing the same 342 rows count as 1,026.
  Use `plots` for the individual counts. `notes` and `warnings` are together at the end, with places
  such as `plots[1].layers[0]`. Use the same places to change a plot:
  `bplot edit figure.json 'plots[1].labels.title=Mass by species' -w`.

Use `facet` instead when every plot is the same one for a different part of the data.
