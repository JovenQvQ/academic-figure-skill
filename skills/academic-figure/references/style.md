# Figure style protocol

## Resolve the constraints

1. Preserve the scientific meaning and requested scope. For a **minor edit**, inherit the face, sizes, mapping, icons and untouched geometry from the baseline. Patch just the target. Flag unrelated problems separately.
2. Honor the user's instructions and the verified venue rules for the intended output. If they conflict, explain the exact conflict and keep a compliant export separate when useful. For a **reference match**, measure only the requested properties at equal placed width. Use the editable source or embedded font data where possible. Disclose approximations for raster or outlined type. Keep existing semantic identities.
3. For **new work**, look for the paper's prior figures, theme and draw.io preferences. Use a compatible project theme before a general preference. Otherwise select the draft defaults below. Record width, family, type sizes, entity mappings and any deviations once for the figure set.
4. Infer a task per panel. The agent reads the method and measurements. The script turns that classification into repeatable settings. For mixed work, establish the typography and role colors in the panel that defines the shared identities. Reuse that theme at each panel's own width, even when the order of the methods changes.

## Select by reading task

Start with the relationship a reader needs to recover. Use the [published examples](published.md) to compare ways of making that relationship visible. A paper can be a useful model for one choice while the current manuscript determines type and color. Keep a given identity consistent across a mixed figure. A method that changes from a blue pictogram to an orange curve needs a reason and a clear key.

| Reader needs to… | Task | Primary encoding | Icon policy |
| --- | --- | --- | --- |
| Trace transformations | `pipeline` | One path, neutral intermediates, one focus | Prefer a meaningful input or output sample over an icon at every step |
| Follow a decision | `routing` | Label mutually exclusive exits, align alternatives | Distinct, labeled destinations such as edge and cloud |
| Track senders or messages | `exchange` | Lanes with stable actor or packet identities | Repeat one actor or payload silhouette only if it helps tracking |
| Understand dependencies | `graph` | Labeled nodes, directed edges, relation key | Use graph marks as the visual vocabulary |
| Compare methods or trends | `comparison` | Position, shape and line by stable ID | Keep the plotting area free of decorative symbols |
| Read ordered values | `magnitude` | Sequential ramp, units and shared range | No icons in cells |
| Read departure from a reference | `deviation` | Diverging ramp at a justified center, labeled colorbar | Distinguish sign, missing observations and zero |

For an unfamiliar case, follow the scientific encoding. A cyclic variable such as phase needs a cyclic map. A categorical matrix needs a discrete key. Avoid forcing either through a magnitude scale. Use [Matplotlib's colormap guidance](https://matplotlib.org/stable/users/explain/colors/colormaps.html).

For a new diagram, choose the [spatial arrangement](layouts.md) independently of the palette. For example, a graph changing across time benefits from aligned snapshots, while a graph assigning roles benefits from a mapping between the two representations. Both use `graph`. Supply the appropriate `--structure` when either distinction matters.

## Type and spacing at final width

**Draft settings** use 178 mm for a framework and 85 mm for a plot when placement is unknown. Below 120 mm try stacking first. Reflow a dense wide figure too. Count the space needed for the longest real labels, arrows, keys and gaps before settling on a layout. If crowded, shorten prose, split stages or move a detail to the caption. Never shrink an entire two-column drawing to make a one-column version without checking type.

| Role | Draft size | Treatment |
| --- | --- | --- |
| Panel identifier | 10 pt | Bold upright, consistent position and case |
| Stage or panel heading | 9.5 pt | Bold, sentence case, aligned to its region |
| Module, axis title, direct label | 8.5 pt | Regular, bold sparingly for key nouns |
| Tick, key, edge condition, short note | 7.5 pt | Regular, high contrast, no long prose |

- Choose one text family per figure set. For a dense diagram use a readable sans such as Arial. A project's serif such as Georgia can carry short stage and module names. For an independent plot DejaVu Sans is portable with Matplotlib. Match the manuscript's math style, italicize variables and keep units, operators and acronyms upright. Reserve monospace for literal code. Verify Greek, minus, subscripts and any CJK glyphs in the actual export. For missing glyphs select a compatible installed family and remeasure.
- Start with two weights, 1.15–1.3 line spacing and about half a label height of inner padding. Align baselines and keep gaps between groups larger than gaps within a group. At print size start near 0.65 pt borders, 0.85 pt connectors, 1 pt icon strokes and 1.35 pt plotted lines. Thin rules can be lighter when they carry no data.
- Compute effective type as `exported pt × placed width / PDF width` in matching width units. For draw.io, multiply desired points by `cropped editor width / (placed mm × 72 / 25.4)`. Include export borders. Verify the resulting PDF after placement. Inspect embedding and substitution, especially when moving between machines.
- Apply the applicable publisher's own rules. For example, [Nature](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/) uses 8 pt bold lowercase panel labels and 5–7 pt for other text. [PLOS ONE](https://journals.plos.org/plosone/s/figures) specifies 8–12 pt with a restricted font list. These are separate publication examples. Check the current target before submission.

## Colors, lines and symbols

### Choose where color belongs

Prefer **light areas and crisp outlines** in a new framework. Keep the page white. Test a neutral version first. Assign an accent to a recurring object, changed relation or decision outcome only when you can name its meaning. Keep repeated checks neutral when the outcomes matter more. Reserve phase colors for the background and common operations for white interiors. Use an explicit reference or the paper's established colors first.

| Task | Selector | Application |
| --- | --- | --- |
| Track individual modules | `garden` | Use mint, lilac, honey, sky and coral module fills. This is the default for routing and exchange diagrams. |
| Show closely related transformations | `lagoon` | Cool module fills. Use labels to separate adjacent blue and aqua steps. Default for pipelines. |
| Distinguish categories | `sorbet` | Warm peach, lemon and rose alongside orchid and sage. Default for graphs. Preserve node labels or category codes. |
| Group a long pipeline into two phases | `porcelain` or `grove` | Use blue and peach, or mint and lilac, as pale backgrounds. Keep the individual steps white. Select this treatment when stage membership matters more than individual module identity. |
| Direct attention to one contribution | `focus` | Use coral for the role named `focus` or `router` and retain neutral gray surroundings. |

For a stage treatment, assign the two stage roles explicitly when constructing the graph. Use each stage's `wash` on a native draw.io container, with its own labels, child modules and internal connectors. The example assigns the planner and DAG to decomposition, and the router, cloud and edge to allocation. For unrelated methods, map the stages from the actual dependencies. Never infer stage membership solely from list order.

### Set fill opacity independently

For new colored modules, use **25% fill opacity** on white. A range of 20–30% keeps broad areas quiet while retaining a hint of hue. Preserve full opacity for borders, arrowheads, icons and labels. The Porcelain and Grove layouts use white steps over pale stage backgrounds. They keep the white surfaces opaque so the background does not show through.

Use `--fill-opacity 25` to set the percentage explicitly. The selector preserves the raw palette colors and estimates the visible colors after compositing in `drawio.visible_fills`. Check contrast against that visible surface. For an opaque-only output, use the composited color at full opacity over the same backdrop. Applying opacity a second time washes out the result. Leave charts, reference matches and existing designs unchanged unless the requested edit calls for a change.

### Select a tone within a hue

The [editable color sheet](../assets/colors.drawio) and [palette data](../assets/palettes.json) provide 16 families and 64 opaque sRGB colors. Each family includes four tones. In the resolved role, `color` is the line tone. A stage or focus treatment can replace the module's `fill` with white or a wash.

| Purpose | Key | Mint example | Use |
| --- | --- | --- | --- |
| Stage background | `wash` | `#E7FAF0` | Large area behind a group of related steps |
| Module | `fill` | `#C0F1D9` | Labeled module or discrete cell |
| Detail | `accent` | `#77DAAF` | Small regions inside symbols. Use the common dark ink for their outlines. |
| Stroke | `line` | `#00865F` | Essential outlines or plot lines over white or the matching pale fill |

The starting [OKLCH](https://www.w3.org/TR/css-color-4/#ok-lab) lightness levels are 0.968, 0.917, 0.815 and 0.550. Chroma decreases where needed for sRGB. Matching lightness within a tier gives parallel modules similar visual weight. Use hue to separate categories. Reserve a progression in lightness for ordered data. See [ColorBrewer on categorical colors](https://colorbrewer2.org/learnmore/schemes_full.html) and [Paul Tol on pale backgrounds](https://sronpersonalpages.nl/~pault/).

In the supplied table the weakest pairing of ink with a module fill exceeds 7.8 to 1. The weakest line against its corresponding fill exceeds 3.6 to 1. A line color may have inadequate contrast against the brighter detail tone. Use dark ink there. Test new pairings separately. These checks measure foreground versus background. They cannot establish that two adjacent hues are distinguishable.

### Preserve meaning

- Give each hue one meaning. Decide whether color identifies a method, entity type or state. Encode other dimensions with labels, position, shape or line style. Reuse the same role IDs across the paper, including reordered and missing series. When showing peer modules, balance their visual weight. For a single focal operation keep its neighbors neutral.
- Use the plan's ink for text, pale fills for grouping and darker strokes for marks. Use hue plus direct labels and an independent cue such as circles with solid lines versus squares with dashed lines. Separate long series lists into labeled panels or design a larger explicit key. Keep the same scale for comparable maps. Avoid red versus green as the sole cue.
- For screen previews, target [4.5 to 1 for ordinary text](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [3 to 1 for essential marks](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) against actual adjacent colors. These WCAG checks are useful heuristics for print. Check [non-color cues](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) by inspecting a grayscale render. Review color-vision simulations where a distinction is difficult. For fills, gradients, alpha blends or text over data, check the actual composited colors too.
- **Icon test.** Keep a symbol if it distinguishes a destination, tracks a recurring object or explains structure faster than text. Omit it when it merely illustrates a verb or adds ambiguity. Use one outline family with equal optical size, stroke and padding. The supplied icons use a 32-unit grid. Place them at a size that preserves the internal gaps, typically 18–23 pt in these examples. Align optically with the label, keep a visible gap and pair unfamiliar symbols with words. Prefer native editable shapes. Record source, license and attribution for outside assets. Avoid emoji, mixed 3D clip art and logos that imply a specific implementation. See [Carbon's icon guidance](https://carbondesignsystem.com/elements/icons/usage/) and [Lucide's construction principles](https://lucide.dev/contribute/icons/design-principles).
- Render at final width. Follow each route without color, read the smallest tick and match each symbol to its label. If a panel fails, repair the source and repeat. Report limitations that remain.

## Run the selector

From the skill folder, using Python 3.9+ and a writable project destination for saved plans, run for example

```sh
python3 scripts/figure_style.py routing --keys planner dag router cloud edge --palette garden --fill-opacity 25 --width-mm 178 --canvas 2018 --strict
python3 scripts/figure_style.py routing --keys planner dag router cloud edge --palette porcelain --width-mm 85
python3 scripts/figure_style.py comparison --keys sum sample --width-mm 85 --mono
python3 scripts/figure_style.py deviation --center 0
python3 scripts/figure_style.py graph --mode match --style /path/to/measured.json
```

Use `--style` with a saved plan or a partial theme. A measured theme could be

```json
{"family":"Georgia","sizes_pt":{"stage":9,"label":8},
 "roles":{"baseline":{"color":"#4E4973","marker":"s","line":"--"},
          "proposed":{"color":"#A84310","marker":"D","line":"-"}}}
```

A plan's `theme` transfers typography and role mappings. Pass the new task, width, active keys and print mode explicitly. Reuse a complete paper key before filtering to a panel. Above five diagram roles or four plot series the selector suggests labeled groups or small multiples. Use the same scales and separate reused marks spatially. For local edits `--mode refine` returns preservation instructions only. A match needs measured properties. Geometry, icon choice and precise reference matching still require visual inspection.

For a new diagram, the selector reads the default family from `~/.drawio-skill/styles/` when available. Its light palette supplies the colors. Use `--palette preset` to keep the preset's colors, with contrast adjustments to faint strokes, or `--preset none` for portable defaults. A specific preset file takes priority over automatic palette selection. No command writes a user preference. A saved theme or manually supplied colors override automatic choices. For instance `{"roles":{"encoder":{"hue":"mint"},"decoder":{"hue":"peach"}}}` selects two named families.

Review `notes` and `warnings`. With `--strict`, unresolved contrast or duplicate mark warnings return status 1. Invalid inputs return 2. A pass does not verify the exported figure.

The [editable symbol sheet](../assets/symbols.drawio) contains `agent`, `query`, `message`, `packet`, `clock`, `router`, `edge` and `cloud`. Keep labels and arrows independent of each icon. See the [insertion example](drawio.md#reusable-symbols).

## Framework examples

These [published illustrations](https://jiangwen-dong.github.io/) inform the design choices. Use the underlying method for the science and borrow only the relevant convention.

| Reference | Reusable idea | Adaptation |
| --- | --- | --- |
| [HybridFlow](https://jiangwen-dong.github.io/images/publications/hybridflow.svg) | Two named stages, a subtask DAG and edge/cloud destinations | Keep the routing condition explicit. Place resource use at the decision and remove decorative symbols. |
| [BANDMAS](https://jiangwen-dong.github.io/images/publications/bandmas.svg) | Recognizable packet stacks across packetization and scheduling | Use one flat packet silhouette, preserve type labels and enlarge only the relevant detail. |
| [Evolving Idea Graphs](https://jiangwen-dong.github.io/images/publications/evolving-idea-graphs.svg) | A graph with different support and contradiction links | Reserve the dash pattern for relations. Use quiet dividers for regions. |
| [S-DAG](https://jiangwen-dong.github.io/images/publications/s-dag.svg) | Stable subject hues across nodes and agents | Add subject codes or labels so the mapping survives grayscale. |
