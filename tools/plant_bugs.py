"""Plant one bug at a time in a copy of the repository, and check that a test fails for each.

A bug that no test notices is a hole in the tests. So is a bug whose line is gone: move it to where the rule lives
now. The gallery's pictures don't count, because tools/update_examples.sh would draw them again with the bug.
Run from anywhere: python3 tools/plant_bugs.py [-k PART_OF_A_NAME] [--jobs N] [--part 1/3]
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

# What goes wrong, the file, whose tests should notice first, the code as it is, and the code with the bug.
# The code has to be there exactly once.
BUGS = [
    # Nothing silent
    ("a title keeps its capital after another word", "lib/plot.blood", "plot", "if out == \"\" { std.text.lower_char(c) } else { c }", "c"),
    ("dropped rows aren't counted", "lib/plot.blood", "plot", "        out[at].count += b.times_of(row)\n", ""),
    ("dropped rows give no warning", "lib/warnings.blood", "plot", "    if rows.dropped.len() > 0 {\n        let why", "    if false {\n        let why"),
    ("unknown keys are ignored", "lib/spec.blood", "plot", "        if !known.contains(key) {\n            r.problems.push(Problem { code: \"unknown_key\"", "        if false {\n            r.problems.push(Problem { code: \"unknown_key\""),
    ("the reader has other limits than the schema", "lib/spec.blood", "plot", "if x.to_f64() >= lo && x.to_f64() <= hi", "if x >= 1 && x.to_f64() <= hi"),
    ("a zero in one part of a union hides zeros worked out in the other", "lib/zeros.blood", "zeros", 'if small is "union" | "intersect" | "except" { return false }', ""),
    ("a zero inside brackets counts as the column's", "lib/zeros.blood", "zeros", "if depth == 0 { out.push(std.text", "if true { out.push(std.text"),
    ("lost letters give no warning", "lib/table.blood", "table", "    if table.not_utf8() is .Some(p) { table.notes.push(p) }\n", ""),
    # Refuse rather than fake
    ("an error names the kind of mark instead of the chart", "lib/bind.blood", "geometry", "each `${name_of(layer.geom)}` has one color", "each `${name_of(Geom.Line)}` has one color"),
    ("a density is named at its rows instead of its lines", "lib/marks.blood", "outlines", "if spec.layers[j].is_closed() { return", "if false { return"),
    ("the name of an outline is written over another line", "lib/outlines.blood", "outlines", "if crosses(d, around) { cost += d.cost }", ""),
    ("the name of an outline is inside another one", "lib/outlines.blood", "outlines", "{ cost += INSIDE }", "{}"),
    # Not for log as well, which would use all the memory.
    ("shares go on a logit axis", "lib/bind.blood", "hostile", "(bars || heights || shares) {", "(bars || heights || (shares && kind is .Log)) {"),
    ("names of cumulative curves are at their last value", "lib/draw.blood", "geometry", "ends.x[k].max(f.xs[ends.panel_of(k)].hi)", "ends.x[k]"),
    ("a bracket misses the middle of wide boxes", "lib/compare.blood", "compare", "split_bars: m.split_bars, ", ""),
    ("a hexbin is taken for tiles with four sides", "lib/draw.blood", "geometry", "draw_tiles(layer.geom is .Hexbin,", "draw_tiles(false,"),
    ("several rows for one bar are drawn over each other", "lib/marks.blood", "plot", "            if c.values.len() > 1 {\n                let name", "            if false {\n                let name"),
    ("shares of negative values are drawn", "lib/marks.blood", "plot", "if position is .Fill && m.value[k] < 0.0 {", "if false {"),
    # Bars and tiles
    ("bars don't start at zero", "lib/marks.blood", "plot", "        m.from.push(0.0)\n        m.to.push(m.value[k])", "        m.from.push(m.value[k] / 2.0)\n        m.to.push(m.value[k])"),
    ("stacked parts overlap", "lib/marks.blood", "plot", "                up += v\n                m.to[k] = up", "                m.to[k] = up + v"),
    # Files read in pieces
    ("a reduced file forgets how many rows a row stands for", "lib/reduce.blood", "reduce", "        r.left[at].tally.rows += 1\n", "        r.left[at].tally.rows = 1\n"),
    ("a reduced file sorts names by the rows that are left", "lib/marks.blood", "reduce", "{ tallies[at].take(b, r, value) }", "{ tallies[at].add(value) }"),
    ("tiles of a reduced file count the rows that are left", "lib/marks.blood", "reduce", "        tallies[at].take(b, r, value)\n", "        tallies[at].add(value)\n"),
    ("a reduced file loses the code that shows it isn't of numbers", "lib/reduce.blood", "reduce", "if n.padded is .Some(found)", "if false && n.padded is .Some(found)"),
    ("a reduced file loses the number that shows it isn't of whole numbers", "lib/reduce.blood", "reduce", "for t in [n.lowest, n.highest, n.broken, n.uneven]", "for t in [n.lowest, n.highest, n.uneven]"),
    ("a reduced sum forgets what rounding took", "lib/marks.blood", "reduce", "lost: t.lost + more.lost }", "lost: t.lost }"),
    ("two rows that are left share one sum", "lib/reduce.blood", "reduce", "if seen.contains(mark) { return false }", ""),
    ("names split by color are sorted by the sum of their parts", "lib/marks.blood", "reduce", "if b.wholes.is_empty() {", "if b.wholes.is_empty() || !b.tallies.is_empty() {"),
    ("a reduced trend forgets how far points are from the line", "lib/reduce.blood", "reduce", "{ r.points[at].miss(r.lines[at], r.place_gate.kind.even(x), r.number_gate.kind.even(y)) }", "{}"),
    ("a reduced trend forgets the ends of x", "lib/reduce.blood", "reduce", "in r.across.tellings(r.is_times()) {", "in r.numbers.tellings(false) {"),
    ("sums of a trend round off", "lib/trend.blood", "trend", "std.f64.fma(a, b, 0.0 - product) + more", "more"),
    ("an outlier in the first row takes digits from all others", "lib/trend.blood", "trend", "(d, (a - (d - back)) - (b + back))", "(d, 0.0)"),
    ("a reduced file mixes numbers and names", "lib/reduce.blood", "reduce", "if k.kind is .Some(other) && other != kind { return .None }", ""),
    ("reduced tiles forget numbers in rows that aren't drawn", "lib/reduce_tiles.blood", "reduce", "else { l.others.take(cell.x, spot, l.gate.kind) }", ""),
    ("a reduced grid stands on the numbers that are left", "lib/reduce_tiles.blood", "reduce", "    l.apart.push(spot)\n", ""),
    ("reduced tiles forget the numbers that decide what their color is", "lib/reduce_tiles.blood", "reduce", "if !z.is_nan() { t.measured.take(z, spot) }", ""),
    ("codes are numbers in reduced tiles", "lib/reduce_tiles.blood", "reduce", "if t.x.padded && !t.x.few || t.y.padded && !t.y.few { return false }", ""),
    ("a theme file keeps tiles from being reduced", "lib/reduce.blood", "reduce", "    if tiled { own.theme", "    if false { own.theme"),
    ("two rows that are left share one tile", "lib/reduce_tiles.blood", "reduce", "if t.z is .Some(_) && seen.contains(tile) { return .Some(false) }", ""),
    ("ids in tiles are written in another way", "lib/reduce_tiles.blood", "reduce", "else if l.few { l", "else if !l.is_numbers() { l"),
    ("the default bins of tiles count the rows that are left", "lib/cut.blood", "reduce", "for r in rows { count += b.times_of(r) }", "count = rows.len()"),
    ("a file that got shorter between its two passes is drawn", "lib/reduce.blood", "reduce", "(r.stat is .Bin || again) && r.row != r.rows", "false"),
    # Statistics
    ("the interval of a mean has a degree of freedom too many", "lib/ranges.blood", "ranges", "critical_value(values.len() - 1, level)", "critical_value(values.len(), level)"),
    ("`in` before a unit is read as inches", "lib/column.blood", "units", 'before == "in" || ', ""),
    ("a count per day is in days", "lib/column.blood", "units", 'if before == "per" { return "" }', ""),
    ("equal weights move a median", "lib/weights.blood", "weights", "(running - total / 2.0).abs() <= rounding", "running == total / 2.0"),
    ("pairs that differ only by rounding are tested", "lib/compare.blood", "compare", "high - low <= 4.0 * std.f64.EPSILON * largest", "high == low"),
    ("the interval of a share is off center", "lib/ranges.blood", "ranges", "(mean + zz / (2.0 * n))", "(mean + zz / n)"),
    ("quartiles are between other values", "lib/spread.blood", "spread", "let at = p * (sorted.len() - 1).to_f64()", "let at = p * sorted.len().to_f64()"),
    ("whiskers reach too far", "lib/spread.blood", "spread", "let reach = 1.5 * (q3 - q1)", "let reach = 2.0 * (q3 - q1)"),
    ("densities are too smooth", "lib/spread.blood", "spread", "0.9 * width * std.f64.pow(n, -0.2)", "1.06 * width * std.f64.pow(n, -0.2)"),
    ("p-values aren't corrected for the number of comparisons", "lib/compare.blood", "compare", "(ps[order[k]] * (ps.len() - k).to_f64())", "(ps[order[k]])"),
    ("ties don't count in Mann-Whitney", "lib/compare.blood", "compare", "        ties += same * same * same - same\n", ""),
    ("rounding a p-value moves it across 0.05", "lib/compare.blood", "compare", "    while p < 0.05 && (std", "    while false && (std"),
    ("corr counts rows with only one value", "cli/corr.blood", "corr", '("(($x) + 0.0 * ($y))", "(($y) + 0.0 * ($x))")', '("(1.0 * ($x))", "(1.0 * ($y))")'),
    ("scientific notation ignores its decimals", "lib/format.blood", "format", "std.text.fmt_f64_sci(size, decimals.to_u64())", "std.text.fmt_f64_sci(size, 15)"),
    ("ticks that aren't powers of ten lose their number", "lib/format.blood", "format", "let bare = f.decimals is .None && all == 0 && !(", "let bare = f.decimals is .None && all == 0 || false && !("),
    ("errors of x are drawn on the y axis", "lib/bind.blood", "ranges", "if strays * 2 <= found { return }", "if true { return }"),
    ("limits that are around x by chance are refused", "lib/bind.blood", "ranges", "if strays * 2 <= found { return }", "if strays == 0 { return }"),
    ("a band beside the line of x against itself is refused", "lib/bind.blood", "ranges", "if beside && !same && ", "if beside && "),
    ("an ellipse for points leaves out that the middle is uncertain", "lib/ellipse.blood", "ellipse", "((s.n * s.n - 1.0) / s.n * tail", "((s.n - 1.0) * (s.n - 1.0) / s.n * tail"),
    ("an ellipse for the mean is the one for points", "lib/ellipse.blood", "ellipse", "let reach = if of_mean {", "let reach = if false {"),
    ("an ellipse ignores the correlation", "lib/ellipse.blood", "ellipse", "s.tall * (s.r * u + (1.0 - s.r * s.r).sqrt() * w)", "s.tall * w"),
    ("an ellipse on a log axis is of the plain numbers", "lib/ellipse.blood", "ellipse", "[kx.even(x) for x in c.values]", "[x for x in c.values]"),
    ("a domain makes an ellipse smaller", "lib/plot.blood", "ellipse", " || layer.geom is .Ellipse\n", "\n"),
    ("two clouds in one ellipse have no warning", "lib/ellipse.blood", "ellipse", "let most = (1.5 / s.n.sqrt()).max(0.1)", "let most = 1.0"),
    ("one normal cloud gets a warning", "lib/ellipse.blood", "ellipse", "(s.n - 3.0) / 2.0", "(s.n - 3.0) / 1.0"),
    ("the report doesn't say that an ellipse is for the mean", "lib/ellipse.blood", "ellipse", "of: if of_mean { .Mean } else { .Points }", "of: .Points"),
    ("rounded numbers are said not to be normal", "lib/ellipse.blood", "ellipse", "s.gap(xs, ys) > most && spread_gap(xs, ys) > most", "s.gap(xs, ys) > most"),
    ("an ellipse ignores a weight", "lib/bind.blood", "ellipse", " || l.mark() is .Trend || l.bootstrap", " || l.bootstrap"),
    ("a caption about the mean settles the ellipse of the points", "lib/choices.blood", "ellipse", "if names_share(part, share) && (of_mean == about) {", "if names_share(part, share) {"),
    ("an axis with an ellipse of the mean is called the mean", "lib/plot.blood", "ellipse", "if !along || u.tile || spec.layers[i].mark() is .Trend { return title }", "if !along || u.tile { return title }"),
    ("the ends of an ellipse lose the time of the day", "lib/ellipse.blood", "ellipse", "if c.meaning is .Date { .Str", "if false { .Str"),
    ("the squares of small numbers vanish in an ellipse", "lib/ellipse.blood", "ellipse", "let size = hi - lo\n", "let size = if hi > lo { 1.0f64 } else { 0.0f64 }\n"),
    ("arrows ignore a reversed axis", "lib/arrows.blood", "arrows", "if s.reversed && !(s.kind is .Category) { -1.0 }", "if false { -1.0 }"),
    ("arrows point down when v is positive", "lib/arrows.blood", "arrows", "0.0 - a.v[k] * each", "a.v[k] * each"),
    ("the reference arrow has another length than its words say", "lib/legend.blood", "arrows", "(s.words.clone(), s.reference * s.each)", "(s.words.clone(), 1.1 * s.reference * s.each)"),
    ("arrows in two units share one scale", "lib/arrows.blood", "arrows", "if measure_of(c) == measure_of(z) { continue }", "if true { continue }"),
    ("tips of arrows go past the axes", "lib/arrows.blood", "arrows", "a.range.hi = if last > to { kind.uneven(last) } else { hi }", "a.range.hi = hi"),
    ("tips of arrows go past the names", "lib/arrows.blood", "arrows", "a.after += last - to", "a.after += 0.0"),
    ("axes of names make room on the wrong side", "lib/arrows.blood", "arrows", "r.reversed == is_x { -1.0f64 }", "r.reversed != is_x { -1.0f64 }"),
    ("arrows are as long as in a plot that fills the page", "lib/layout.blood", "arrows", "arrow_scale(spec, b, art.marks, p.w, p.h)", "arrow_scale(spec, b, art.marks, 600.0, 400.0)"),
    ("arrows too short to see aren't reported", "lib/arrows.blood", "arrows", "if short * 4 > moving {", "if false {"),
    ("a format rounds the reference arrow", "lib/arrows.blood", "arrows", "f.tick_texts([x], 1.0e-9, 6)", "f.tick_texts([x], 1.0e9, 6)"),
    ("arrows without a number are drawn as zero", "lib/plot.blood", "arrows", "for c in [u.u, u.v] {", "for c in [u.u] {"),
    ("the strongest arrow is the first", "lib/arrows.blood", "arrows", "if s > strength(a.u[top], a.v[top]) { top = k }", ""),
    ("the lines of a density hold another share", "lib/paired_density.blood", "paired_density", "let k = std.num.min(std.num.max((share * n.to_f64()", "let k = std.num.min(std.num.max(((1.0 - share) * n.to_f64()"),
    ("the lines of a density ignore the correlation", "lib/paired_density.blood", "paired_density", "(tilt_of(a, b), times", "(0.0 * tilt_of(a, b), times"),
    ("a few points far away tilt a density", "lib/paired_density.blood", "paired_density", "(tilt_of(a, b), times", "(tilt_of(xs, ys), times"),
    ("a density of pairs goes below zero", "lib/paired_density.blood", "paired_density", "lo: if lo >= 0.0 { kind.even(0.0) }", "lo: if false { kind.even(0.0) }"),
    ("what zero mirrors is cut off", "lib/paired_density.blood", "paired_density", "let more = if mirrored {", "let more = if false && mirrored {"),
    ("a place is higher or lower than the lines say", "lib/paired_density.blood", "paired_density", "let part = 0.5 + along", "let part = 0.5 - along"),
    ("tied points are said to be a share", "lib/choices.blood", "paired_density", "let most = 0.05", "let most = 1.0"),
    ("the lines of a density aren't explained", "lib/choices.blood", "paired_density", "let .Regions(regions) = art.marks[i].detail else { continue }", "let .Regions(regions) = art.marks[i].detail else { continue }\n        if i < 99 { continue }"),
    ("a line goes through points at the same place", "lib/paired_density.blood", "paired_density", "    while k < n && falling[k] >= falling[k - 1] * 0.999999999 { k += 1 }\n", ""),
    ("the gaps between clouds are hidden", "lib/paired_density.blood", "paired_density", "raised(xs, ys, lx, ly, wide * part, tall * part, tilt)", "raised(xs, ys, lx, ly, wide, tall, tilt)"),
    ("clouds beside each other tilt the lines", "lib/paired_density.blood", "paired_density", "(part < IN_PARTS || ", "("),
    ("points at a limit tilt the lines", "lib/paired_density.blood", "paired_density", "const MANY_TIED: f64 = 0.1", "const MANY_TIED: f64 = 1.0"),
    ("a tilted bump is as high as one without a tilt", "lib/paired_density.blood", "paired_density", " - 0.5 * std.f64.ln(1.0 - s.tilt * s.tilt)", ""),
    ("subjects that are measured twice are clouds of their own", "lib/paired_density.blood", "paired_density", "let near = (0.1 * n.to_f64()).round().max(FEWEST_NEIGHBORS)", "let near = 1.0f64"),
    ("the order of rows changes which places are compared", "lib/paired_density.blood", "paired_density", "places.push(order[from])", "places.push(from)"),
    ("a place with many points decides for the others", "lib/paired_density.blood", "paired_density", ".max(LONELY)) / times[i])", ".max(LONELY)))"),
    ("points at the same place count as each other's neighbors", "lib/paired_density.blood", "paired_density", "times[i] * own", "own"),
    ("one color decides where a density ends", "lib/paired_density.blood", "paired_density", "let (lo, hi) = c.extent(rows)", "let (lo, hi) = c.extent([rows[0]])"),
    ("shares count points that aren't shown", "lib/plot.blood", "paired_density", "let computed = if layer.geom is .Contour { false }", "let computed = if false { false }"),
    ("the width of dates is in seconds", "lib/paired_density.blood", "paired_density", "s.wide * s.bump / (if b.x.kind is .Time { DAY } else { 1.0 })", "s.wide * s.bump"),
    ("95% in a caption explains a line for 5%", "lib/choices.blood", "paired_density", "if !(last >= 48 && last <= 57 || last == 46) { return true }", "return true"),
    ("a few pairs have a density", "lib/paired_density.blood", "paired_density", "const FEWEST_PAIRS: u64 = 10", "const FEWEST_PAIRS: u64 = 3"),
    ("a stem has caps behind its point", "lib/ranges.blood", "ranges", "(value == u.low || value == u.high)", "value == u.low"),
    ("every range beside points loses its caps", "lib/ranges.blood", "ranges", "value is .Some(_) && (value == u.low || value == u.high)", "value is .Some(_)"),
    ("a range that is around y is refused", "lib/bind.blood", "ranges", "if x.values[r] < a || x.values[r] > b { return }", ""),
    ("a tick is written as another number", "lib/format.blood", "format", "while f.error(xs[i], own[i]) > free[i] {", "while false {"),
    ("ticks with a format are unevenly spaced", "lib/format.blood", "format", "if (a - b).abs() > 0.001 * a { return [] }", ""),
    ("chosen ticks without a format are rounded to the same number", "lib/scale.blood", "format", "while decimals < 10 && ((std", "while false && ((std"),
    ("ticks that need more decimals than the format has don't get them", "lib/scale.blood", "format", "else if labels is .None { labels = f.longer_texts(places, TICK_SLACK, if log { 4 } else { 0 }) }", ""),
    ("a share just under 1 is written as 1", "lib/format.blood", "scale", "share * ((1.0 - x) / x).min(1.0)", "share"),
    ("negative numbers have no square root", "lib/scale.blood", "scale", "if x < 0.0 { -((-x).sqrt()) } else { x.sqrt() }", "x.sqrt()"),
    ("a logit is a log", "lib/scale.blood", "scale", "std.f64.ln(x / (1.0 - x))", "std.f64.ln(x)"),
    ("shares of 0 and 1 have a place on a logit axis", "lib/scale.blood", "scale", "(k is .Logit && (x <= 0.0 || x >= 1.0))", "(k is .Logit && (x < 0.0 || x > 1.0))"),
    ("percent is taken for shares on a logit axis", "lib/bind.blood", "scale", "if kind is .Logit && fits && meaning is .Percent {", "if false {"),
    ("bars are stacked on a square root axis", "lib/plot.blood", "scale", "if !(kind is .Sqrt) ||", "if true ||"),
    ("a band from zero stretches a log axis", "lib/plot.blood", "scale", "if !side.kind.lacks(v) { lo = lo.min(v)", "if true { lo = lo.min(v)"),
    ("a rule at zero stretches a log axis", "lib/plot.blood", "scale", "if side.kind.lacks(place) {", "if false {"),
    ("half a count is a tick on a square root axis", "lib/scale.blood", "scale", "if whole || meaning.is_whole() { step = step.max(1.0) }", ""),
    ("whole numbers fall into uneven bins on a square root axis", "lib/marks.blood", "scale", "let n = if kind is .Sqrt { kind.uneven(x) } else { x }", "let n = x"),
    ("a short logit axis has more ticks than fit", "lib/scale.blood", "scale", " if i % apart == 0]", "]"),
    ("values near 1 are written as 1 on a logit axis", "lib/marks.blood", "scale", "    if c.on_logit { return share_words(x, 3, c.meaning) }\n", ""),
    ("chosen shares near 1 are written as 1", "lib/scale.blood", "scale", "    if kind is .Logit { return [Tick { value: x, label: share_words(x, 6, meaning) } for x in at] }\n", ""),
    ("a log axis ends at infinity", "lib/scale.blood", "scale", "(hi * room).min(LAST_PLACE)", "hi * room"),
    ("a color scale takes the log of numbers that have none", "lib/plot.blood", "plot", "{ above_zero(b, usable)? }", "{}"),
    ("the ends of a color scale aren't checked", "lib/bind.blood", "plot", 'let _ = k.domain(ends, meaning.is_time(), meaning is .Duration, kind, "scales.color.domain")', "let _ = kind"),
    ("reduced small multiples share the rows that are left", "lib/reduce.blood", "reduce", "(panel << 50 | hue", "(hue"),
    ("reduced tiles of small multiples share the rows that are left", "lib/reduce_tiles.blood", "reduce", "(panel << 50 | sx", "(sx"),
    ("names in reduced small multiples are sorted by rows without a panel", "lib/reduce.blood", "reduce", "if r.sorts && has_panel && state == 0", "if r.sorts && state == 0"),
    ("bins of small multiples are for numbers without a panel", "lib/reduce.blood", "reduce", "if has_panel && why == 0 { r.numbers", "if why == 0 { r.numbers"),
    ("tiles of small multiples are for numbers without a panel", "lib/reduce_tiles.blood", "reduce", "t.panels.has(panel) && ", ""),
    ("numbers without a panel don't say what a column is", "lib/reduce.blood", "reduce", "    let place = plain_cell(data, spans[r.places.at])", "    if !has_panel { return true }\n    let place = plain_cell(data, spans[r.places.at])"),
    ("a code in a row without a panel is forgotten", "lib/reduce_tiles.blood", "reduce", " && !l.padded)", ")"),
    ("a reduced file draws zeros on a log axis", "lib/reduce.blood", "reduce", "if g.kind.lacks(x) { 1 } else ", ""),
    ("a file read in pieces keeps shares of 0 on a logit axis", "lib/reduce.blood", "reduce", "if g.kind.lacks(x) { 1 } else ", "if g.kind is .Log && x <= 0.0 { 1 } else "),
    ("a reduced file draws numbers outside the domain", "lib/reduce.blood", "reduce", "if !any_place && (x < g.lo || x > g.hi) { 2 } else ", ""),
    ("a reduced sum leaves out numbers outside the domain", "lib/reduce.blood", "reduce", "r.number_gate.refuses(y, true)", "r.number_gate.refuses(y)"),
    ("a reduced histogram mixes the reasons why rows aren't drawn", "lib/reduce.blood", "reduce", "{ slot = NOT_IN_BINS + why }", "{ slot = NOT_IN_BINS }"),
    ("reduced tiles mix the reasons why rows aren't drawn", "lib/reduce_tiles.blood", "reduce", "{ 1 + why } else { cell.slot }", "{ 1 } else { cell.slot }"),
    ("reduced tiles are mixed with rows that aren't drawn", "lib/reduce_tiles.blood", "reduce", "if drawn { 2 } else if t.z", "if t.z"),
    ("log bins forget which numbers have a log that isn't whole", "lib/reduce.blood", "reduce", "if !(kind is .Linear) && n.uneven is .None", "if false && n.uneven is .None"),
    ("numbers that aren't drawn don't say what a histogram is of", "lib/reduce.blood", "reduce", "else { r.others.take(place, x, row, .None, r.place_gate.kind) }", "else { true }"),
    ("names in a reduced file are sorted by numbers without a log", "lib/reduce.blood", "reduce", "if r.sorts && has_panel && state == 0", "if r.sorts && has_panel"),
    ("log bins don't know that their column is of whole numbers", "lib/reduce.blood", "reduce", "choose_bins(telling, layer, column, kind", "choose_bins(telling, layer, Column { meaning: .Number, ..column }, kind"),
    ("a reduced trend on a log axis fits the numbers themselves", "lib/reduce.blood", "reduce", "r.points[at].add(r.place_gate.kind.even(x)", "r.points[at].add(x"),
    ("log tiles forget which numbers have a log that isn't whole", "lib/reduce_tiles.blood", "reduce", "if !(kind is .Linear) && e.even", "if false && e.even"),
    ("sums at places with the same log are added up", "lib/reduce.blood", "reduce", "along.even(b.columns[place].values[row])", "b.columns[place].values[row]"),
    ("tiles keep every row of numbers that share a place", "lib/reduce_tiles.blood", "reduce", "if !l.few && l.different.contains(place) { return }", ""),
    ("a reduced trend forgets the ends of x that aren't drawn", "lib/reduce.blood", "reduce", "if slot > 0 && !r.across.take", "if slot == 1 && !r.across.take"),
    ("a reduced histogram on y takes the scale of x", "lib/reduce.blood", "reduce", "gate_of(if r.spec.aes.x is .Some(_)", "gate_of(if r.spec.aes.x is .Some(_) || true"),
    ("a reduced sum on x takes the scale of y", "lib/reduce.blood", "reduce", "gate_of(if of == y", "gate_of(if of == y || true"),
    ("reduced tiles on the numbers themselves mix the reasons", "lib/reduce_tiles.blood", "reduce", "cell.slot > 0 && (!l.few || (", "cell.slot > 0 && (("),
    ("a time of day doesn't show that a reduced column holds times", "lib/reduce.blood", "reduce", "if kind is .Time { x % DAY != 0.0 } else", "if false { true } else"),
    ("a time of day in a row that isn't drawn is forgotten by a histogram", "lib/reduce.blood", "reduce", "r.others.take(place, x, row, .None, r.place_gate.kind)", "r.others.take(place, x, row, .None)"),
    ("a time of day in a row that isn't drawn is forgotten by tiles", "lib/reduce_tiles.blood", "reduce", "l.others.take(cell.x, spot, l.gate.kind)", "l.others.take(cell.x, spot)"),
    ("a time is written without its part of a second", "lib/time.blood", "reduce", "let text = if x == whole {", "let text = if true {"),
    ("a time is written as another one", "lib/time.blood", "reduce", "if read_time(std.bytes.of_str(text)) == x { text } else { \"\" }", "text"),
    ("the part of a second that decides bins is forgotten", "lib/reduce.blood", "reduce", "if !(kind is .Linear) && n.uneven is .None", "if !(kind is .Linear | .Time) && n.uneven is .None"),
    ("the part of a second that decides tiles is forgotten", "lib/reduce_tiles.blood", "reduce", "if !(kind is .Linear) && e.even", "if !(kind is .Linear | .Time) && e.even"),
    ("a time that can't be written counts as missing in a histogram", "lib/reduce.blood", "reduce", "(r.stat is .Linear || r.numbers.are_written())", "true"),
    ("a time in a row that isn't drawn can't be written and counts as missing", "lib/reduce.blood", "reduce", "&& r.others.are_written()", ""),
    ("a time that can't be written counts as missing in a trend", "lib/reduce.blood", "reduce", "&& r.across.are_written()", ""),
    ("a time that can't be written counts as missing in tiles", "lib/reduce_tiles.blood", "reduce", 't.x.text(s.x) == ""', "false"),
    ("tiles with many times on y are always read whole", "lib/reduce_tiles.blood", "reduce", "|| (c == t.y.at && t.y.is_times())", ""),
    ("years of days by a name are read twice", "lib/reduce_tiles.blood", "reduce", "if l.is_times() { MORE_TIMES } else { 1 }", "1"),
    ("a sum is of a column that is set to have names", "lib/reduce.blood", "reduce", "r.can_measure(y) && ", ""),
    ("an order without a type doesn't make a reduced column names", "lib/reduce.blood", "reduce", "if field.meaning is .None && field.levels.len() > 0 { .Some(.Category) } else { field.meaning }", "field.meaning"),
    ("a cell that isn't a weekday counts as one", "lib/reduce.blood", "reduce", "return if x.is_nan() { .None } else { .Some((.Weekday, x)) }", "return .Some((.Weekday, x))"),
    ("dates with the same weekday are kept apart", "lib/reduce.blood", "reduce", "return if x.is_nan() { .None } else { .Some((.Weekday, x)) }", "return if x.is_nan() { .None } else { .Some((.Weekday, std.f64.NAN)) }"),
    ("a converted column is reduced", "lib/reduce.blood", "reduce", 'if f.display_unit != "" {', "if false {"),
    ("the bins of a reduced column forget its set type", "lib/reduce.blood", "reduce", "table.column(0, r.spec.fields.lookup(r.names[r.places.at]) ?? Field.new(.None))", "table.column(0, Field.new(.None))"),
    ("tiles forget the set type of x", "lib/reduce.blood", "reduce", "        r.tiles.x.kept.set = r.set_for(r.tiles.x.at)\n", ""),
    ("months in a column of identifiers share a place", "lib/reduce.blood", "reduce", ".Category | .Ordered | .Id => return", ".Category | .Ordered => return"),
    ("months in an ordered column share a place", "lib/reduce.blood", "reduce", ".Category | .Ordered | .Id => return", ".Category | .Id => return"),
    ("tiles forget the set type of y", "lib/reduce.blood", "reduce", "        r.tiles.y.kept.set = r.set_for(r.tiles.y.at)\n", ""),
    ("durations among numbers are reduced", "lib/reduce.blood", "reduce", "if k.kind is .Some(other) && other != kind {", "if k.kind is .Some(other) && other != kind && k.set is .None {"),
    ("a control character is cut from a name", "lib/reduce.blood", "reduce", "b < ' ' && !(b", "false && !(b"),
    ("a file is read for a setting of a column that it doesn't have", "lib/reduce.blood", "reduce", "if !r.lent.contains(name) { return false }", ""),
    ("a reducer doesn't know which scales are the figure's", "lib/reduce.blood", "reduce", "    r.shared = figure.shared_with(i)\n", ""),
    ("a setting of the figure for a column of another plot stops a reducer", "lib/reduce.blood", "reduce", "    r.lent = figure.fields.keys()\n", ""),
    ("tiles look for the names of the figure's shapes", "lib/reduce.blood", "reduce", "; own.scales.shape.values = Map.new() }", " }"),
    ("a file that one plot needs whole is also read in pieces", "cli/figure.blood", "main", "if ways[i] is .None { for", "if false { for"),
    ("a file that the figure's facts need is also read in pieces", "cli/figure.blood", "main", "if spec.facts.is_empty() { [] } else { [path.clone() for (_, path) in spec.files()] }", "[]"),
    ("a file is read in pieces although another isn't there", "cli/figure.blood", "main", "?? false) { return out }", "?? false) { continue }"),
    ("a reduced plot says how many rows the file of another has", "cli/figure.blood", "main", "            tables.push(Map.new())\n            inputs", "            inputs"),
    ("a plot that is done takes the rows of the next pass", "lib/reduce.blood", "reduce", "if !g.done[i] && !g.each[i].take(data, spans)", "if !g.each[i].take(data, spans)"),
    ("a plot takes rows while another looks for its numbers", "lib/reduce.blood", "reduce", "if !g.looks { return for", "if true { return for"),
    ("only one plot of a file has to find its numbers", "lib/reduce.blood", "reduce", "        if g.each[i].looks() { g.looks = true }\n", ""),
    ("the search for the numbers of a mean goes on to the end of the file", "lib/reduce.blood", "reduce", "        if looked && !g.looks { return g.start_again() }\n", "        if looked && !g.looks { let _ = g.start_again() }\n"),
    ("a header only has to suit the first plot of its file", "lib/reduce.blood", "reduce", "if !g.each[i].take_header(data, spans) { break false }", "if !g.each[i].take_header(data, spans) { break i > 0 }"),
    ("the byte order mark is a part of the first name of a large file", "lib/keep.blood", "keep", "let from = csv.bom_len(p.head)", "let from: u64 = 0"),
    ("a large file that changes meanwhile is drawn", "cli/pieces.blood", "main", ".Done => return is_same(before, std.sys.Fs.stat_fd(file)?)", ".Done => return true"),
    ("a column that a spec's key names isn't kept", "lib/keep.blood", "keep", "                out.push(keys[i].clone())\n", ""),
    ("a column in a list of layers isn't kept", "lib/keep.blood", "keep", "for i in 0..items.len() { add_words(items[i], mut out) }", ""),
    ("a wrong name is told with only the kept columns", "lib/table.blood", "keep", "if t.header.is_empty() { t.names.clone() } else { t.header.clone() }", "t.names.clone()"),
    ("a kept cell loses its doubled quotes", "lib/keep.blood", "keep", "quoting: spans[i].quoting }", "quoting: .Plain }"),
    ("a kept row has too few cells", "lib/keep.blood", "keep", "if spans.len() != k.table.header.len() { return .GiveUp }", "if spans.len() < k.kept.len() { return .GiveUp }"),
    ("a blank line is a row of the kept columns", "lib/keep.blood", "keep", "if is_blank(mut spans, k.table.header.len()) { continue }", ""),
    ("lost letters in a kept column aren't told", "lib/keep.blood", "keep", "if k.table.has_lost_letters(cells, bytes) { return .GiveUp }", ""),
    ("lost letters are looked for in all kept cells at once", "lib/keep.blood", "keep", "if std.bytes.is_ascii(t.data[bytes..t.data.len()]) { return false }", "if std.bytes.is_valid_utf8(t.data[bytes..t.data.len()]) { return false }"),
    ("lost letters in a name of a large file aren't told", "lib/keep.blood", "keep", """if names[i].contains("\\u{FFFD}") { return false }""", ""),
    ("two kept columns share a name", "lib/keep.blood", "keep", "catch { Problem { .. } => return false }", "catch { Problem { .. } => {} }"),
    ("dates and decimal commas of kept columns aren't read", "lib/keep.blood", "keep", "    k.table.tidy(k.file.delimiter == ';')\n", ""),
    ("a kept column has no commas as decimal points", "lib/keep.blood", "keep", "k.table.tidy(k.file.delimiter == ';')", "k.table.tidy(false)"),
    ("a query gets only the columns that the spec names", "lib/keep.blood", "keep", """if spec.query != "" || !spec.facts.is_empty() { return true }""", "if !spec.facts.is_empty() { return true }"),
    ("facts get only the columns that the spec names", "lib/keep.blood", "keep", """if spec.query != "" || !spec.facts.is_empty() { return true }""", """if spec.query != "" { return true }"""),
    ("a test of groups doesn't see the column that pairs them", "lib/keep.blood", "keep", "    for layer in spec.layers { if layer.takes_rows_for_subjects() { return true } }\n", ""),
    ("a plot of a figure doesn't say that it needs all columns", "lib/keep.blood", "keep", "    for plot in spec.plots { if plot.needs_all_columns() { return true } }\n", ""),
    ("commas in a large file are decimal points", "lib/keep.blood", "keep", "k.table.tidy(k.file.delimiter == ';')", "k.table.tidy(true)"),
    ("a wrong name in a figure is told with only the kept columns", "lib/figure.blood", "keep", "for n in inputs[j].table.all_names() {", "for n in inputs[j].table.names {"),
    ("the first layer decides the ends of the colors", "lib/plot.blood", "plot", "if usable[i].drawn.len() > usable[fullest].drawn.len() { fullest = i }", "if usable[i].drawn.len() > usable[fullest].drawn.len() { fullest = 0 }"),
    ("a damaged gzip file is drawn as far as it goes", "cli/pieces.blood", "main", "if unpacking.join_ok() { step } else { .GiveUp }", "let _ = unpacking.join_ok(); step"),
    ("the last piece of a gzip file is lost", "cli/pieces.blood", "main", "|| (raw.is_empty() && !piece.is_empty())) &&", ") &&"),
    ("a gzip file of several parts isn't read in pieces", "cli/pieces.blood", "main", "std.num.max(3 * size, ", "std.num.max(size, "),
    ("a gzip file with a wrong checksum is drawn", "cli/pieces.blood", "main", "Error.Truncated | std.compress.gzip.Error.ChecksumMismatch | std.compress.gzip.Error.OutputTooLarge => false", "Error.Truncated | std.compress.gzip.Error.OutputTooLarge => false\n        std.compress.gzip.Error.ChecksumMismatch => true"),
    ("a gzip file that holds no text is drawn", "cli/pieces.blood", "main", "if first && is_other(piece)", "if false && is_other(piece)"),
    ("a file too short for gzip is looked for its last bytes", "cli/pieces.blood", "main", "if size < 18 || ", "if "),
    ("a gzip file is split without unpacking it", "cli/pieces.blood", "main", "if packed { unpacked_pass(file, push) }", "if false { unpacked_pass(file, push) }"),
    ("a plot decodes all columns of a Parquet file", "lib/typed.blood", "cli/typed_tests.blood", "if words is .Some(used) { [i for i", "if words is .Some(used) && used.is_empty() { [i for i"),
    ("a message leaves out the columns that weren't read", "lib/typed.blood", "cli/typed_tests.blood", "t.header = std.mem.replace(mut t.names, move names)", "t.names = move names"),
    ("a plot decodes all columns of a file on disk", "cli/figure.blood", "typed", "load_table(path, base, s.words)?", "load_table(path, base)?"),
    ("a plot decodes all columns of a piped file", "cli/main.blood", "typed", "table_from(path, std.mem.take(mut raw), shelf.words)?", "table_from(path, std.mem.take(mut raw))?"),
    ("a description leaves out columns", "cli/main.blood", "typed", "load_data(spec, input.base, mut Shelf { keeps: false, words: .None,", "load_data(spec, input.base, mut Shelf { keeps: false, words: spec.words(),"),
    ("an Arrow file gives the wrong column", "lib/arrow_file.blood", "cli/typed_tests.blood", "c.places = [c.places[i] for i in kept]", "c.places.truncate(kept.len())"),
    ("a Parquet file gives the wrong column", "lib/parquet_file.blood", "cli/typed_tests.blood", "let c = file.columns[places[at]]", "let c = file.columns[at]"),
    ("a large Parquet file is read whole", "cli/pieces.blood", "typed", "if in_groups(path, base, r.clone()) is .Some(tables) { return .Some(tables) }", ""),
    ("a small Parquet file is read by groups", "cli/pieces.blood", "typed", "if groups.rows() < least { return .None }", ""),
    ("a file too short for Parquet is looked for its description", "cli/pieces.blood", "typed", "if before.len < 12 { return .None }", ""),
    ("the description of a Parquet file can be longer than the file", "cli/pieces.blood", "typed", "if tail > before.len || ", "if "),
    ("rows before the first number are lost", "lib/parquet_groups.blood", "cli/typed_tests.blood", "if p.group > 0 { p.group = 0; return .Again }", ""),
    ("rows of the first group before the first number are lost", "lib/parquet_groups.blood", "cli/typed_tests.blood", "            row = 0\n", ""),
    ("a Parquet file with a damaged start is drawn", "cli/pieces.blood", "typed", "if !read_part(file, 0, 4, mut bytes)? || !bytes.view_of().eq(b\"PAR1\") { return .None }", ""),
    ("a name matches a column with spaces around it", "lib/parquet_groups.blood", "cli/typed_tests.blood", "if c.name.trim() != c.name { return .None }", ""),
    ("a group of rows can be larger than memory", "lib/parquet_groups.blood", "parquet_groups", "if g.rows > most { return false }", ""),
    ("a small file can have any number of rows", "lib/parquet_groups.blood", "parquet_groups", "f.rows() <= most || f.rows() / MOST_PER_BYTE <= size", "true"),
    ("only the first plot of a figure gets its columns", "lib/reduce.blood", "cli/typed_tests.blood", "for r in g.each { out.append_move(r.spec.words()?) }", "for r in g.each[0..1] { out.append_move(r.spec.words()?) }"),
    ("the first of the groups that are kept is counted once", "lib/parquet_groups.blood", "cli/typed_tests.blood", "for g in held {", "for g in held[1..held.len()] {"),
    ("groups of rows give the wrong column", "lib/parquet_groups.blood", "cli/typed_tests.blood", "spans[p.places[i]] =", "spans[i] ="),
    ("groups of rows lose the notes about the file", "lib/parquet_groups.blood", "cli/typed_tests.blood", "if c.zoned], p.file.left_out)", "if c.zoned], [])"),
    ("a time of day has more than 60 minutes", "lib/typed.blood", "typed", "    push_two(mut out, s / 60 % 60)", "    push_two(mut out, s / 60 % 100)"),
    ("times in UTC are only told for columns that are used", "lib/parquet_file.blood", "cli/typed_tests.blood", "[c.name.clone() for c in file.columns if c.zoned]", "[file.columns[p].name.clone() for p in places if file.columns[p].zoned]"),
    ("one mark in two panels keeps small multiples from being reduced", "lib/reduce.blood", "reduce", "split_of(b, u, row) * b.grid.count + b.grid.of(row)", "split_of(b, u, row)"),
    ("numbers that are drawn split a reduced plot", "lib/reduce.blood", "reduce", "if c.at == at { break true }", ""),
    ("log colors keep tiles from being reduced", "lib/reduce.blood", "reduce", "; own.scales.color = plain_colors()", ""),
    # Rounding, which went wrong several times
    ("corr answers when the digits are lost", "cli/corr.blood", "corr", "count($a) > 2 AND $xx > 1e-12 * avg($a * $a) AND $yy > 1e-12 * avg($b * $b)", "count($a) > 2"),
    ("a large offset hides the difference of two means", "lib/compare.blood", "regression", "let origin = if hi - lo < lo.abs().min(hi.abs()) { lo } else { 0.0 }", "let origin: f64 = 0.0"),
    ("fits lose small residuals", "lib/trend.blood", "trend", "let left = p.left.total()", "let left = (syy - p.around(p.xy, p.across, p.up) * p.around(p.xy, p.across, p.up) / spread).max(0.0)"),
    ("a flat line has an r2", "lib/trend.blood", "trend", "if syy > 0.0 { .Some((1.0 - left / syy).max(0.0)) } else { .None }", "if syy > 0.0 { .Some((1.0 - left / syy).max(0.0)) } else { .Some(0.0) }"),
]

IGNORED = shutil.ignore_patterns(".git", ".blood", "target", "gallery", "__pycache__")


def tests(folder, jobs, *flags):
    """Runs the tests of a copy. Returns how many ran, which failed, and all output."""
    result = subprocess.run(["blood", "test", *flags], cwd=folder, capture_output=True, text=True,
                            env={**os.environ, "BLOOD_JOBS": str(jobs)}, timeout=900)
    output = result.stdout + result.stderr
    # Code that doesn't compile fails without this line, which is no proof that a test noticed anything.
    counts = re.search(r"picked=(\d+) .*?failed=(\d+) .*?refused=(\d+)", output)
    if not counts or counts[2] == "0" and counts[3] != "0":
        return 0, 0, output
    return int(counts[1]), int(counts[2]), output


def plant(bug, jobs):
    name, file, near, code, broken = bug
    text = (ROOT / file).read_text()
    if text.count(code) != 1:
        return name, "STALE", f"the code to break is {text.count(code)} times in {file}"
    with tempfile.TemporaryDirectory(prefix="bplot-bug-") as folder:
        copy = Path(folder) / "bplot"
        shutil.copytree(ROOT, copy, ignore=IGNORED)
        (copy / file).write_text(text.replace(code, broken))
        # One file of tests is quick and mostly notices. Only all of the library's can say that none does.
        # The tests of the program include the gallery, so for its files only the ones named here count.
        package = file.split("/")[0]
        # `lib/` can't open files, so `cli/` tests its readers.
        targets = [near] if "/" in near else [f"{package}/{near}_tests.blood", *(["lib"] if package == "lib" else [])]
        for target in targets:
            picked, failed, output = tests(copy, jobs, "--fail-fast", target)
            if picked == 0 or failed:
                break
    if picked == 0:
        return name, "BROKEN", "no test ran:\n" + output[-1500:]
    if failed == 0:
        return name, "MISSED", f"{picked} tests of {target} pass with this bug in {file}"
    return name, "caught", "" if target != "lib" else f"But not by lib/{near}_tests.blood, which makes this slower"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("-k", default="", metavar="TEXT", help="only bugs with this in their name")
    parser.add_argument("--jobs", type=int, default=4, help="how many bugs to try at the same time")
    parser.add_argument("--part", default="1/1", metavar="N/OF", help="only this part of the bugs, so that several computers can share them")
    args = parser.parse_args()
    bugs = [bug for bug in BUGS if args.k in bug[0]]
    part = re.fullmatch(r"([1-9]\d*)/([1-9]\d*)", args.part)
    if not part or int(part[1]) > int(part[2]):
        parser.error(f"`{args.part}` isn't a part, such as 1/3")
    bugs = bugs[int(part[1]) - 1::int(part[2])]
    if not bugs:
        parser.error(f"no bug has `{args.k}` in its name, or this part has none of them")
    workers = max(1, (os.cpu_count() or 2) // (args.jobs + 1))
    # Tests that fail anyway would catch every bug.
    picked, failed, output = tests(ROOT, workers, "lib")
    if picked == 0 or failed:
        sys.exit("the tests have to pass before planting bugs:\n" + output[-3000:])
    bad = 0
    with ThreadPoolExecutor(args.jobs) as pool:
        for name, verdict, why in pool.map(lambda bug: plant(bug, workers), bugs):
            bad += verdict != "caught"
            print(f"{verdict}: {name}" + (f". {why}" if why else ""), flush=True)
    print(f"{len(bugs) - bad} of {len(bugs)} planted bugs caught")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
