<!-- Written by tools/update_guide.sh from bplot guide themes. Change cli/guide.blood instead. -->

## Themes and palettes

A theme is the background and the colors that suit it. A palette is the colors of the data. Any of them works with
any plot. Leave both out unless asked: the usual ones are chosen to be easy to read.

| Theme | Look |
|---|---|
| `light` | The usual one: a quiet grid on white, for reports, pages and light slides |
| `dark` | The same on dark gray, for dark slides, pages and dashboards |
| `print` | Black axes with tick marks and no grid, as journals like it |
| `minimal` | No grid and no axis lines, for plots with their values written on them |
| `tokyo-night` | Deep blue with bright colors, for screens and terminals |

- **Use one** with `"theme": "print"`, or try it without changing the spec: `bplot draw plot.json --theme dark -o dark.png`.
- **Change parts** with an object. Only what you name changes:
  `"theme": {"base": "light", "paper": "#fffaf0", "ink": "#2b2b2b", "grid": "none", "colors": ["#3d5a80", "#ee6c4d"]}`.
  `paper` is the background and `ink` the words. Softer words, the grid and the axes get shades between the two, so
  there is nothing else to set. `colors` are for names, in order, and the first is also the color of plain marks.
- **Share a theme** by saving that object in a file: `"theme": "brand.json"`. The path is relative to the spec, and
  every spec that names it follows its changes. `"theme": {"base": "brand.json", "grid": "none"}` changes parts of it.
- **`"color": "ink"`** in a layer's `set` is the color of the theme's words, so prefer it to a fixed black or white.

A color for one name comes first, then the palette, then the theme's `colors`.

- **A palette by name:** `"scales": {"color": {"palette": "tol-bright"}}`. `"reverse": true` turns it around.
- **Your own colors:** `"palette": ["#3d5a80", "#ee6c4d", "#98c1d9"]`. Names take them in order. For numbers they
  are steps of a smooth scale, low to high. They are used exactly as written, and the report warns about
  colors that are faint or hard to tell apart.
- **One name:** `"values": {"control": "#999999"}`, which also works on top of a palette. For one color for a whole
  layer, use `"set": {"color": "#0072b2"}`.

All the named palettes suit the common kinds of color blindness. On `dark` with more than six names, prefer
`tol-bright` or `tol-muted` to the usual colors:

| Palette | For | Colors | Look |
|---|---|---|---|
| `okabe-ito` | names | 8 | The usual one |
| `tol-bright` | names | 7 | Clean and lively, for lines and points |
| `tol-muted` | names | 9 | Softer, with the most colors |
| `viridis` | amounts, low to high | smooth | The usual one: purple to yellow |
| `cividis` | amounts, low to high | smooth | Blue to yellow, the calmest |
| `magma` | amounts, low to high | smooth | Black to cream, good on `dark` |
| `blues` | amounts, low to high | smooth | Light to dark blue, good in print |
| `greens` | amounts, low to high | smooth | Light to dark green |
| `vik` | numbers around a middle | smooth | Blue to brown-red |
| `rdbu` | numbers around a middle | smooth | Red to blue. `reverse` makes high values red |

Shades for amounts also work for names with an order, such as small, medium and large. Shades that would vanish into
the background are left out. Palettes with a middle put it at zero when there are values on both sides. For another
middle, such as 100, set `domain` to two ends that are equally far from it: `[80, 120]`. The colors of a list of
your own are evenly spaced over `domain`, so with five colors the third is in the middle.

To make one line or bar stand out, name its color and give the others a quiet one:
`"scales": {"color": {"values": {"Oslo": "#d55e00", "Lima": "#b8bec8", "Quito": "#b8bec8"}}}`.
