# Examples

Open a chart by name or choose **spec** to see how to draw it. From the repository root,
run `bplot draw examples/trend.json -o trend.png` to try one. Keep the CSV files and the theme file
beside these specs: their paths are relative to the JSON file.

### Compare categories

[bars](bars.png) ([spec](bars.json)) · [grouped-bars](grouped-bars.png) ([spec](grouped-bars.json)) · [stacked-bars](stacked-bars.png) ([spec](stacked-bars.json)) · [totals](totals.png) ([spec](totals.json)) · [shares](shares.png) ([spec](shares.json)) · [pyramid](pyramid.png) ([spec](pyramid.json))

### Explore distributions

[histogram](histogram.png) ([spec](histogram.json)) · [curves](curves.png) ([spec](curves.json)) · [boxes](boxes.png) ([spec](boxes.json)) · [violins](violins.png) ([spec](violins.json)) · [medians](medians.png) ([spec](medians.json)) · [means](means.png) ([spec](means.json))

### Compare measurements and uncertainty

[scatter](scatter.png) ([spec](scatter.json)) · [shapes](shapes.png) ([spec](shapes.json)) · [bubbles](bubbles.png) ([spec](bubbles.json)) · [trend](trend.png) ([spec](trend.json)) · [ranges](ranges.png) ([spec](ranges.json)) · [brackets](brackets.png) ([spec](brackets.json)) · [binned](binned.png) ([spec](binned.json))

### Follow changes over time

[lines](lines.png) ([spec](lines.json)) · [forecast](forecast.png) ([spec](forecast.json)) · [named-lines](named-lines.png) ([spec](named-lines.json)) · [highlight](highlight.png) ([spec](highlight.json)) · [dark](dark.png) ([spec](dark.json)) · [months](months.png) ([spec](months.json)) · [durations](durations.png) ([spec](durations.json)) · [schedule](schedule.png) ([spec](schedule.json))

### Combine or split data

[heatmap](heatmap.png) ([spec](heatmap.json)) · [palette](palette.png) ([spec](palette.json)) · [panels](panels.png) ([spec](panels.json)) · [own-scales](own-scales.png) ([spec](own-scales.json)) · [pace](pace.png) ([spec](pace.json)) · [journal](journal.png) ([PDF](journal.pdf), [spec](journal.json)) · [figure](figure.png) ([spec](figure.json)) · [joined](joined.png) ([spec](joined.json)) · [headline](headline.png) ([spec](headline.json))

### Choose a theme

[print](print.png) ([spec](print.json)) · [minimal](minimal.png) ([spec](minimal.json)) · [tokyo-night](tokyo-night.png) ([spec](tokyo-night.json)) · [own-theme](own-theme.png) ([spec](own-theme.json), [theme file](harbor-theme.json))

## About these files

Each spec here is a recipe from `bplot guide recipes`, with the plot it draws. The tests compare new
plots with these files byte for byte. After a change that is meant to alter plots, run
`tools/update_examples.sh` and look at the pictures that changed.

`penguins.csv` is the [Palmer Penguins](https://allisonhorst.github.io/palmerpenguins/) data (CC0).
The other files are made up. `countries.csv` and `cities.csv` hold rough
figures, not real statistics.
