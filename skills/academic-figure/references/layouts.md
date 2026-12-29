# Layouts for multi-module methods

Start with a sentence the reader should be able to explain by tracing the diagram. List the objects and the relationships required to support it. For every branch, identify whether all paths execute, exactly one executes or a path can be empty. For every join, specify what it consumes. For every loop, specify what changes, what stays fixed and when it stops.

## Choose the organizing relationship

Use a simple sequence when the steps form a chain. For a more involved method, choose the row that explains the main contribution. A figure can use one structure for the overview and a second inside a panel if they answer different questions.

| Reader's question | Selector option | Arrangement and editable example |
| --- | --- | --- |
| How does a repeated operation make one decision? | `--structure overview-detail` | Put the complete process above an enlargement of one step. Refer to the detail by panel letter. In **HybridFlow**, the scheduler revisits the ready queue while the executor updates resource use. Keep these return paths separate. |
| How does training affect a live decision? | `--structure offline-online` | Align the live path across the top, fit the model below it and stack tests beside the live path. In **BANDMAS**, only the fitted predictor crosses phases. Label each failure outcome beside its own test. |
| What changed in one iteration? | `--structure state-update` | Put the same nodes in matching positions before and after the update. Place parallel edits between snapshots. In **Evolving Idea Graphs**, a skipped edit contributes nothing. The decision uses the updated encoding. Trace the next round along the outer edge. |
| How does one representation control another? | `--structure graph-mapping` | Keep identities, relative positions and directions consistent across representations. In **S-DAG**, a connectivity grid becomes a selected graph, then an expert team. Use the same letters for retained subjects and experts. |

The [draw.io book](../assets/layouts.drawio) follows this order. These are worked schematics. Replace example data, labels, decisions and links from the new method. Copy a page into a working file and keep the original book intact. Each example uses four editor units per placed point before cropping.

For a new method the agent infers the structure from the source. The selector returns the layout, the book path relative to the skill, the source page ID and the template's original width. For example, from the skill folder run

```sh
python3 scripts/figure_style.py graph --structure state-update --width-mm 178 --strict
python3 scripts/figure_style.py graph --structure graph-mapping --width-mm 85 --strict
```

Omit the option when the pattern does not fit, when matching a reference or when revising a small detail. During a reference match, transfer only the geometry that preserves the new method's dependencies.

## Lay out in placed units

1. **Reserve space first.** Convert the width with `mm × 72 / 25.4`. Measure the longest actual label in each column using the intended typeface. Budget space for its padding, the arrowhead and any condition before adding the next column. At 85 mm there are about 241 pt available. Four 55 pt boxes and three 12 pt gaps already require 256 pt before margins.
2. **Create a reading path.** Anchor the start, decision and output. Align comparable stages. Keep panel letters in reading order and use explicit cross-references for expansions. An expansion describes the same operation, so a second execution arrow would change the method.
3. **Resolve the dense region.** Give each branch a separate exit and each join a separate entry. Put short conditions beside their arrows. Use a side column for shared inputs, profiles or repeated tests. Take feedback around the perimeter and label the state it carries. Include a key when a line pattern has a special meaning within a graph.
4. **Reflow at column width.** Stack related panels and preserve identity across them. A small structural adjacency grid can replace a tangle of candidate edges. Explain what the cells mean. If cells represent scores, plot the measured matrix from data. Move secondary prose to the caption or split the figure before reducing type.
5. **Check the paths.** Walk one normal case, each exceptional exit and a second iteration when applicable. Compare repeated IDs and edge sets. Check the PDF at placement size in color and grayscale. Move a connected module in a copy. Verify the ports, bends, labels and any replaceable icons after the move.

Keep broad fills at the project's chosen opacity. Use alignment, grouping and line patterns to signal structure. Adding a module rarely requires another hue.

## Balance spacing and alignment

Work at the placed width. Use the longest label and the densest set of connections to size each repeated module. Then lay out the entire row or column from a shared origin. Calculate each next position as the previous edge plus the chosen gap. Evenly spaced centers produce uneven gaps when module widths differ.

| Relationship | What to align | Starting point in the examples |
| --- | --- | --- |
| Repeated operations | Match outer heights, title baselines and icon centers. Center smaller elements on the path. | A two-line module is 32 pt high. Start with 4 pt above and below two 12 pt lines. |
| Stacked alternatives | Give parallel lanes identical left and right edges. Match the outside edges of their shared input to the full stack. | Evolving Idea Graphs uses 8 pt between lanes and 18 pt between connected columns. |
| Connected stages | Measure from border to border. Allow separate space for conditions, joins and turns. | Start with 12 pt in a column or 16 pt in a wide panel. BANDMAS allows 14 pt for a vertical arrow with a side label. |
| Panels and keys | Align heading rules with the content below. Center a key beside its corresponding row. | Leave about 8 pt from a rule to a module, allowing extra room for any column labels. |

Treat these as starting dimensions. Check the actual rendered ink. A group with transparent margins can make an attached arrow look disconnected. A sloping decision edge changes the space available to a branch label. Anchor short conditions to their connectors using relative edge labels, then adjust their offsets to clear the border and arrowhead.

Review the export twice. First inspect the silhouette at reduced size. Look for an isolated void, a broken column or a heading extending into an adjacent path. Then inspect at print size. Check the narrowest gap, the longest label, arrowheads and outer padding. Shorten unused routes and move a whole group before changing a single box. When a dense row needs more room, give its peers the same spacing and measure again. For generated figures, test the relevant shared edges and gaps in the saved source.
