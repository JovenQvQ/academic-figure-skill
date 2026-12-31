# Quantitative results and analyses

## Define the quantity

Identify the table or logs, version, transformations, split, unit of observation, grouping, metric direction and denominator. Check fraction versus percentage, absolute versus relative improvement, pooling versus averaging, duplicate keys and missing observations. Preserve the raw inputs. When runs, subjects or queries repeat, distinguish the observation from the independent sampling unit.

| Question | Starting choice | Evidence check |
| --- | --- | --- |
| Which method performs better? | Aligned points, paired dots or grouped bars | Match evaluation conditions. Give bar lengths a meaningful zero baseline. |
| What changes with scale or time? | Points or lines over ordered x | Use actual spacing, label log scales and leave gaps for missing observations. |
| How variable are runs? | Raw points, paired changes or a distribution | Preserve pairing and sample counts. State the summary. |
| Where is the trade-off? | Scatter with labeled axes | Define units and which direction is preferable. |
| How do two factors interact? | Heatmap or small multiples | Use comparable scales, disclose normalization and distinguish missing cells from zero. |

Report what is averaged, relevant sample counts, and what any interval represents in the figure or caption. Keep SD, SE and confidence intervals distinct. Check pairing, dependence, and resampling units before interpreting variability. Never infer uncertainty from an aggregate alone. Matplotlib's `yerr` expects nonnegative distances. For bounds containing the estimate use `[estimate - lower, upper - estimate]`. For intervals excluding it, draw the endpoints directly.

Example ambiguity: retrieving an exact neighbor and predicting its class are different tasks. Name the reference set for recall, confirm the numerator and denominator, and distinguish query count from the number of neighbor slots. A descriptive summary of a fixed test split does not establish a population effect.

## Sweeps and paired comparisons

Use the [published plot examples](published.md#comparing-measured-results) to choose an encoding. From the skill folder, save the sweep plan in a fresh working directory and reuse its theme for the paired comparison.

```sh
work=$(mktemp -d)
python3 scripts/figure_style.py comparison --view sweep --keys sum sample --width-mm 96 --strict > "$work/sweep.json"
python3 scripts/figure_style.py comparison --view parity --keys sample sum --width-mm 76 --style "$work/sweep.json" --strict
```

When combining panels, pass the first plan back as `style` in Python or via `--style` in the CLI to preserve series identity if key order changes. The plans specify presentation. The renderer must verify the underlying pairs and scales.

- **Sweep.** Retain the actual x coordinates of the tested settings. If a multiplicative budget uses a log scale, state the base and label the settings. Mark a relevant measured point on every series. Check the coordinates read back from the drawn lines. Keep direct labels clear of neighboring lines.
- **Parity.** Match observations by stable ID before plotting. Check that metric definitions, units, evaluation cases and denominators are comparable. The first key supplies x and the second supplies y. Use identical limits, ticks and transforms and call `ax.set_aspect(**plan["axes"])`. Draw the equality line over the common domain. A point above the line means a larger y value. Whether that is better depends on the metric.
- **Dense or tied points.** Move labels with offsets and leaders while keeping measured points fixed. Explicitly annotate multiplicity for exact ties. If the comparison needs the precise order or magnitude of differences, use paired dots or a sorted difference plot.
- **Claims.** State the unit represented by each point. An advantage for every subgroup mean can coexist with losses on individual cases. Compute paired counts before making any claim about individual cases. Report differences from full-precision estimates.

## Separate computation from presentation

- **New plot.** Inspect the plotted table, then independently reproduce at least one value for each calculation and check boundaries or exceptions. Preserve stable identifiers for panels, series and observations. Keep ordering deliberate. When evidence is incomplete, leave a gap, offer a clearly labeled sketch or prepare code with explicit required fields.
- **Reference.** Extract type sizes, markers, strokes, palette by role, legend placement and spacing. Apply them through a local style context. Choose scales, limits and normalization from the comparison. Do not import another experiment's values or imply a significance result from its annotations.
- **Local edit.** Run the baseline in the same environment if possible. Patch the target formatter, legend or artist. Compare series identities, x/y arrays, uncertainty, units, transformations, stacking, category order and limits. For an intentional data update, check changed keys, recomputed summaries and preserved rows separately.

## Optional numeric check for appearance-only revisions

When a plot has several series or panels, capture the actual plotting inputs after aggregation and transformation, or read back artist coordinates. Write the same tidy CSV schema before and after. Include scientific keys, units, counts and bounds where relevant. Keep display labels separate from stable IDs. Comparing the raw input file to itself does not test a plot.

```sh
python3 scripts/compare_values.py before.csv after.csv --key panel series point --numeric x y
```

Run from the skill folder with Python 3.9+. The checker requires identical columns and unique nonempty textual keys. Listed numeric columns compare as exact finite decimals, other fields as strings. Use `--missing NA` for explicitly coded missing numeric values. Exit 0 means keyed equality, 1 a difference and 2 invalid input. File order is ignored. For ordering-sensitive plots include an explicit sequence column. This check cannot detect hidden points, different axis transforms or a changed visual mapping. Inspect those independently.

## Export reproducibly

For a [resolved style](style.md), use `with mpl.rc_context(plan["rc"]):` and `figsize=(plan["width_mm"]/25.4, height_mm/25.4)`. Select each series by its scientific ID from `plan["theme"]["roles"]`. Pass its `color`, `marker` and `line` as `color`, `marker` and `linestyle`. Check font availability and choose math text that harmonizes with the paper. For a signed map, pass the planned colormap and an explicit normalization such as `mpl.colors.CenteredNorm(vcenter=plan["center"], halfrange=span)` when equal distances on both sides are meaningful. Inspect the colorbar and any saturated cells.

Use the project's environment and paths. A minimal pattern for a new figure with prepared arrays is

```python
import matplotlib as mpl
import matplotlib.pyplot as plt

with mpl.rc_context({"pdf.fonttype": 42, "svg.fonttype": "none",
                     "savefig.bbox": None}):
    fig, ax = plt.subplots(figsize=(width_mm / 25.4, height_mm / 25.4),
                           layout="constrained")
    ax.plot(x, y, marker="o")
    ax.set(xlabel=x_label, ylabel=y_label)
    fig.savefig("results.pdf")
    fig.savefig("results.png", dpi=300)
    plt.close(fig)
```

Keep text live when practical. SVG text can depend on local fonts. Tight cropping can change physical dimensions. Check the PDF page box and render it at the intended size. Inspect marks under legends, extreme values, tick collisions, glyph substitution and any apparent gaps. Rerun from a clean output location and provide the working command and dependencies.

See Matplotlib's [size guide](https://matplotlib.org/stable/gallery/subplots_axes_and_figures/figure_size_units.html), [style controls](https://matplotlib.org/stable/users/explain/customizing.html), [error bars](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.errorbar.html) and [savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html). For ML papers see the [NeurIPS checklist](https://neurips.cc/public/guides/PaperChecklist) on uncertainty and reproducibility.
