# Gallery

50 plots, each with the spec that draws it. Click a picture to see it full size. From the repository root, run
`bplot draw examples/trend.json -o trend.png` to try one. Keep the CSV files and the theme files beside these specs:
their paths are relative to the JSON file.

## Finished charts

These tell a story, with titles that take their numbers from the data.

<table>
<tr>
<td width="50%" valign="top"><a href="coffee.png"><img src="coffee.png" alt="coffee"></a><br>

**coffee** · [spec](coffee.json) · [theme file](editorial-theme.json)<br>Bubbles sized by price over a smooth trend, with only the best ones named

</td>
<td width="50%" valign="top"><a href="night-trains.png"><img src="night-trains.png" alt="night-trains"></a><br>

**night-trains** · [spec](night-trains.json) · [theme file](midnight-theme.json)<br>A forecast on a dark theme of its own, with names at the ends of the lines

</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="warming.png"><img src="warming.png" alt="warming"></a><br>

**warming** · [spec](warming.json)<br>A heatmap around zero, with the number in every tile

</td>
<td width="50%" valign="top"><a href="commutes.png"><img src="commutes.png" alt="commutes"></a><br>

**commutes** · [spec](commutes.json) · [theme file](coast-theme.json)<br>Violins and boxes in a panel for each city

</td>
</tr>
<tr>
<td width="50%" valign="top"><a href="population.png"><img src="population.png" alt="population"></a><br>

**population** · [spec](population.json) · [theme file](editorial-theme.json)<br>A population pyramid with ages in order

</td>
<td width="50%" valign="top"><a href="festival.png"><img src="festival.png" alt="festival"></a><br>

**festival** · [spec](festival.json) · [theme file](editorial-theme.json)<br>A plan with a marked week and a deadline

</td>
</tr>
</table>

## Compare categories

<table>
<tr>
<td width="33%" valign="top"><a href="bars.png"><img src="bars.png" alt="bars"></a><br>

**bars** · [spec](bars.json)<br>Totals for each name, largest first, with their values

</td>
<td width="33%" valign="top"><a href="grouped-bars.png"><img src="grouped-bars.png" alt="grouped-bars"></a><br>

**grouped-bars** · [spec](grouped-bars.json)<br>Values side by side. Changes go up and down from zero

</td>
<td width="33%" valign="top"><a href="stacked-bars.png"><img src="stacked-bars.png" alt="stacked-bars"></a><br>

**stacked-bars** · [spec](stacked-bars.json)<br>Totals split into parts

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="totals.png"><img src="totals.png" alt="totals"></a><br>

**totals** · [spec](totals.json)<br>Stacked bars with the size of each part and the total

</td>
<td width="33%" valign="top"><a href="shares.png"><img src="shares.png" alt="shares"></a><br>

**shares** · [spec](shares.json)<br>Parts of a whole, in a fixed order

</td>
<td width="33%" valign="top"><a href="pyramid.png"><img src="pyramid.png" alt="pyramid"></a><br>

**pyramid** · [spec](pyramid.json)<br>Two sides, without minus signs

</td>
</tr>
</table>

## Explore distributions

<table>
<tr>
<td width="33%" valign="top"><a href="histogram.png"><img src="histogram.png" alt="histogram"></a><br>

**histogram** · [spec](histogram.json)<br>How one number is spread

</td>
<td width="33%" valign="top"><a href="curves.png"><img src="curves.png" alt="curves"></a><br>

**curves** · [spec](curves.json)<br>How one number is spread in a few groups

</td>
<td width="33%" valign="top"><a href="boxes.png"><img src="boxes.png" alt="boxes"></a><br>

**boxes** · [spec](boxes.json)<br>Medians, quarters and outliers, side by side

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="violins.png"><img src="violins.png" alt="violins"></a><br>

**violins** · [spec](violins.json)<br>The shape of each group, with its median and quarters

</td>
<td width="33%" valign="top"><a href="medians.png"><img src="medians.png" alt="medians"></a><br>

**medians** · [spec](medians.json)<br>Every row, with a line at the median of each name

</td>
<td width="33%" valign="top"><a href="means.png"><img src="means.png" alt="means"></a><br>

**means** · [spec](means.json)<br>Every row, with the mean on top

</td>
</tr>
</table>

## Compare measurements and uncertainty

<table>
<tr>
<td width="33%" valign="top"><a href="scatter.png"><img src="scatter.png" alt="scatter"></a><br>

**scatter** · [spec](scatter.json)<br>Two numbers, colored by a name

</td>
<td width="33%" valign="top"><a href="shapes.png"><img src="shapes.png" alt="shapes"></a><br>

**shapes** · [spec](shapes.json)<br>Groups in color and shape, which also works in gray print and for color-blind readers

</td>
<td width="33%" valign="top"><a href="bubbles.png"><img src="bubbles.png" alt="bubbles"></a><br>

**bubbles** · [spec](bubbles.json)<br>Four columns and names, on a log scale

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="trend.png"><img src="trend.png" alt="trend"></a><br>

**trend** · [spec](trend.json)<br>A straight fit for each color, with a 95% band

</td>
<td width="33%" valign="top"><a href="ranges.png"><img src="ranges.png" alt="ranges"></a><br>

**ranges** · [spec](ranges.json)<br>Error bars: means with their 95% confidence ranges, side by side

</td>
<td width="33%" valign="top"><a href="brackets.png"><img src="brackets.png" alt="brackets"></a><br>

**brackets** · [spec](brackets.json)<br>Whether groups differ: brackets with p-values, corrected for the number of comparisons

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="binned.png"><img src="binned.png" alt="binned"></a><br>

**binned** · [spec](binned.json)<br>Where most rows are, for two numbers (a 2D histogram). Best for thousands of rows

</td>
<td width="33%" valign="top"><a href="both-errors.png"><img src="both-errors.png" alt="both-errors"></a><br>

**both-errors** · [spec](both-errors.json)<br>Error bars in both directions: each layer has its own columns, and a range with only `y` goes along x

</td>
<td width="33%" valign="top"><a href="agreement.png"><img src="agreement.png" alt="agreement"></a><br>

**agreement** · [spec](agreement.json)<br>A Bland–Altman plot: whether two methods agree, with the mean difference and its limits of agreement

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="volcano.png"><img src="volcano.png" alt="volcano"></a><br>

**volcano** · [spec](volcano.json)<br>A volcano plot: how much each gene changes, and how sure that is. The log axis needs no `-log10` in SQL

</td>
<td width="33%" valign="top"><a href="stems.png"><img src="stems.png" alt="stems"></a><br>

**stems** · [spec](stems.json)<br>A stem plot: a line from zero to each value. With names instead of numbers, it is a lollipop chart

</td>
<td width="33%" valign="top"><a href="clusters.png"><img src="clusters.png" alt="clusters"></a><br>

**clusters** · [spec](clusters.json)<br>Where the points of each color are common: lines that hold a quarter, half and three quarters of them

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="ellipses.png"><img src="ellipses.png" alt="ellipses"></a><br>

**ellipses** · [spec](ellipses.json)<br>How far each group spreads, and how sure its mean is: an ellipse for 95% of the points and a dashed one for the mean

</td>
<td width="33%" valign="top"><a href="winds.png"><img src="winds.png" alt="winds"></a><br>

**winds** · [spec](winds.json)<br>An arrow for the direction and strength at each place, with a reference arrow for the length

</td>
<td width="33%" valign="top"><a href="dose-response.png"><img src="dose-response.png" alt="dose-response"></a><br>

**dose-response** · [spec](dose-response.json)<br>A dose and its response, where shares from 0 to 1 become straight lines on a logit axis

</td>
</tr>
</table>

## Follow changes over time

<table>
<tr>
<td width="33%" valign="top"><a href="lines.png"><img src="lines.png" alt="lines"></a><br>

**lines** · [spec](lines.json)<br>Change over time, with a target

</td>
<td width="33%" valign="top"><a href="forecast.png"><img src="forecast.png" alt="forecast"></a><br>

**forecast** · [spec](forecast.json)<br>Real numbers that go on as a dashed forecast, with the last real one in both so that the lines join

</td>
<td width="33%" valign="top"><a href="named-lines.png"><img src="named-lines.png" alt="named-lines"></a><br>

**named-lines** · [spec](named-lines.json)<br>Lines with their names instead of a legend, and a shaded period

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="highlight.png"><img src="highlight.png" alt="highlight"></a><br>

**highlight** · [spec](highlight.json)<br>One line that stands out from the others

</td>
<td width="33%" valign="top"><a href="dark.png"><img src="dark.png" alt="dark"></a><br>

**dark** · [spec](dark.json)<br>For a dark slide or page

</td>
<td width="33%" valign="top"><a href="months.png"><img src="months.png" alt="months"></a><br>

**months** · [spec](months.json)<br>Dates added up by month, with chosen colors

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="durations.png"><img src="durations.png" alt="durations"></a><br>

**durations** · [spec](durations.json)<br>Times such as 28:40, with a smooth trend and a goal

</td>
<td width="33%" valign="top"><a href="schedule.png"><img src="schedule.png" alt="schedule"></a><br>

**schedule** · [spec](schedule.json)<br>A schedule or Gantt chart: from a start to an end for each name

</td>
</tr>
</table>

## Combine or split data

<table>
<tr>
<td width="33%" valign="top"><a href="heatmap.png"><img src="heatmap.png" alt="heatmap"></a><br>

**heatmap** · [spec](heatmap.json)<br>A number for each pair of names, with its value

</td>
<td width="33%" valign="top"><a href="palette.png"><img src="palette.png" alt="palette"></a><br>

**palette** · [spec](palette.json)<br>Values above and below zero, with a named palette

</td>
<td width="33%" valign="top"><a href="panels.png"><img src="panels.png" alt="panels"></a><br>

**panels** · [spec](panels.json)<br>The same plot for each value of a column

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="own-scales.png"><img src="own-scales.png" alt="own-scales"></a><br>

**own-scales** · [spec](own-scales.json)<br>Panels with a scale each, for numbers in different units

</td>
<td width="33%" valign="top"><a href="pace.png"><img src="pace.png" alt="pace"></a><br>

**pace** · [spec](pace.json)<br>A running total against a dashed line, with commas in the numbers

</td>
<td width="33%" valign="top"><a href="journal.png"><img src="journal.png" alt="journal"></a><br>

**journal** · [spec](journal.json) · [PDF](journal.pdf)<br>A figure for a paper, one column wide. Draw it with `-o figure.pdf`

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="figure.png"><img src="figure.png" alt="figure"></a><br>

**figure** · [spec](figure.json)<br>Three plots on one page for a paper, with letters and one legend

</td>
<td width="33%" valign="top"><a href="joined.png"><img src="joined.png" alt="joined"></a><br>

**joined** · [spec](joined.json)<br>Two files joined and worked out with SQL first

</td>
<td width="33%" valign="top"><a href="headline.png"><img src="headline.png" alt="headline"></a><br>

**headline** · [spec](headline.json)<br>A title and subtitle whose numbers come from the data

</td>
</tr>
</table>

## Choose a theme

<table>
<tr>
<td width="33%" valign="top"><a href="print.png"><img src="print.png" alt="print"></a><br>

**print** · [spec](print.json)<br>Black axes and no grid, for a journal

</td>
<td width="33%" valign="top"><a href="minimal.png"><img src="minimal.png" alt="minimal"></a><br>

**minimal** · [spec](minimal.json)<br>Bars with their values, and nothing else

</td>
<td width="33%" valign="top"><a href="tokyo-night.png"><img src="tokyo-night.png" alt="tokyo-night"></a><br>

**tokyo-night** · [spec](tokyo-night.json)<br>Lines on deep blue

</td>
</tr>
<tr>
<td width="33%" valign="top"><a href="own-theme.png"><img src="own-theme.png" alt="own-theme"></a><br>

**own-theme** · [spec](own-theme.json) · [theme file](harbor-theme.json)<br>Colors from a theme file that many plots can share

</td>
</tr>
</table>

## About these files

Each spec here is a recipe from `bplot guide recipes`, with the plot it draws. The tests compare new
plots with these files byte for byte. After a change that is meant to alter plots, run
`tools/update_examples.sh` and look at the pictures that changed.

`penguins.csv` is the [Palmer Penguins](https://allisonhorst.github.io/palmerpenguins/) data (CC0).
The other files are made up. `countries.csv` and `cities.csv` hold rough
figures, not real statistics.
