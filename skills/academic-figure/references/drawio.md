# Method overviews and pipelines

## From method to graph

Map each important relationship to a source, target, payload and condition. Trace the main forward pass first. Separate data flow, shared weights, control and supervision. Mark a training-only path only when supported. Distinguish alternative routes from simultaneous inputs. Use the paper's symbols, dimensions and order of operations. Resolve unclear direction or conditioning before drawing a definitive arrow.

Choose structure to explain the contribution. A chain shows successive transformations. Parallel lanes support comparisons or fusion. A shared backbone can branch into task-specific heads. Show repetition with a count when justified. Use a small inset for the proposed operation when it cannot be understood at overview scale. Keep explanatory prose in the caption.

For methods with multiple phases, parallel decisions or repeated state, use the [layout guide](layouts.md) and [native draw.io pages](../assets/layouts.drawio). Allocate space with the actual labels first. Trace a complete example including every decision that changes its destination.

For a paper-style diagram, select one [published precedent](published.md#explaining-a-method) for the relationship. Where a representation changes, try a small worked object in the space a generic module would occupy. Keep its identifier stable. Use the caption to distinguish an illustrative route from a recorded example. A measured grid needs its data source, normalization and units. When a path crosses a phase boundary, label what travels on it and verify that moving the phase in a copy keeps its local shapes and internal routes together.

For example, in two-stage search, coarse features select candidate IDs. Reranking also needs the original features. Show that dependency explicitly or label it inside the reranking step. Test that the drawing cannot be read as reconstructing original features from compressed ones.

## Author the source

- Resolve the [visual style](style.md) at placement width. With `--canvas`, use the plan's `drawio.fontSize` and `drawio.strokeWidth` in editor units. Match `fontFamily` to `theme.family`. Use `theme.ink` for labels and role colors for symbols and borders. Keep label text live. For each repeated symbol, group its native shapes and caption under one stable parent. Inspect the exported face, size and baseline after cropping.
- For a generator-owned figure, compare a fresh render with the user's current diagram before regenerating. Reconcile manual changes. For a directly edited file, patch that file on a working copy. If only an export exists, check for an embedded model and verify it reproduces the visible figure.
- Use native editable objects and stable page and cell IDs. Group module labels, glyphs and ports with their owner. When editing, preserve existing page order, layers, grouping, metadata, manual geometry and unrelated waypoints.
- In new draw.io XML, link semantic connectors to actual source and target IDs. Give each edge an `mxGeometry` with `relative="1"` and `as="geometry"`. Either fixed attachment points on shapes or floating perimeter connections can follow a move. Coordinate-only endpoints can stay behind. Parent invisible ports to the owning component. Free lines can be appropriate for annotations and separators.
- Use connector direction and line patterns consistently. Reserve a visual accent for the contribution. In a reference match, map each shape and line treatment by its meaning. Explain symbols that readers cannot infer. Leave enough room for labels and arrowheads, especially at joins.
- Follow the [spacing and alignment checks](layouts.md#balance-spacing-and-alignment). Give repeated modules common bounds and baselines. For a label that should follow an arrow, use a child vertex with `edgeLabel` style, the edge ID as parent and relative geometry. Place a short condition at the midpoint with an offset away from the stroke. Check the visible clearance after moving either endpoint.
- When including measured examples such as score grids, calculate their contents from the source data. Preserve intrinsic image proportions and state any normalization or cropping.

## Light module fills

Set the module cell’s `fillColor` to its base swatch and apply the plan's `drawio.fillOpacity` separately. For example, `fillColor=#C0F1D9;fillOpacity=25;strokeColor=#00865F;strokeOpacity=100;` gives the planner a light mint interior. Avoid changing the cell’s global `opacity`, which also fades the outline. Keep the labels, connectors and icon accents at full strength. Inspect the actual PDF over the intended paper color.

## Reusable symbols

Copy a named group from [symbols.drawio](../assets/symbols.drawio) or import [drawio_symbol.py](../scripts/drawio_symbol.py) with the skill's scripts folder on the Python path. Keep the adjacent label separate and editable. The helper scales the native geometry and strokes together. Use `single=True` for a single replaceable icon inside a module. The original sheet uses groups for convenient copying. Use a new key per occurrence. For an existing parent cell `destination` and an uncompressed XML model, a 20 pt symbol with a 4 pt inset uses

```python
from drawio_symbol import insert_symbol
u = plan["drawio"]["units_per_pt"]
insert_symbol(model.find("root"), "cloud", parent="destination", key="cloud-1",
              x=4*u, y=4*u, size=20*u, ink=plan["theme"]["ink"], single=True,
              accent=plan["theme"]["roles"]["cloud"].get("accent"))
```

Attach all semantic connectors to the parent module or its ports. Its icon can then be selected, recolored, [replaced with a library shape](https://www.drawio.com/docs/manual/shapes/replace-shapes/) or removed. Use the fill control for the icon accent and the stroke control for the outline. For manual replacement on request, also offer an editable copy with reserved space. Test that removing a symbol leaves every label, connector and endpoint intact. Supply the native `.drawio` file directly.

## Inspect source and revisions

Run the checker from the skill folder, or give its absolute path. It uses Python 3.9+ and reads native XML, including compressed pages.

```sh
python3 scripts/check_drawio.py method.drawio
python3 scripts/check_drawio.py revised.drawio --before original.drawio
python3 scripts/check_drawio.py revised.drawio --before original.drawio --only-label method rerank
```

The last example requires a change to the label field alone on page ID `method`, cell ID `rerank`. It checks cell content, order and page settings, excluding viewport offsets and file-level metadata. It cannot tell whether the new text is correct or whether HTML within the label also changed. Compare the rendered result. Use the ordinary report when a label edit also needs resizing.

Exit 2 indicates invalid input or usage. Exit 1 indicates a structural error in the candidate or a failed scope check. A plain `--before` reports differences without rejecting them. Review warnings such as free endpoints even on exit 0. Add `--strict` for diagrams where every connector should be attached and all review items resolved. If available, use the installed drawio-skill validator for additional layout diagnostics.

## Inspect the rendered result

With draw.io Desktop's CLI, a single-page export can use

```sh
drawio -x -f png --width 1600 -o method.png method.drawio
drawio -x -f pdf --crop -o method.pdf method.drawio
```

Check the selected page, page count and bounds. Keep the editable file separately. For new or rewired diagrams, move a connected module in a disposable copy, re-render and verify that lines still meet the correct objects and avoid unrelated content. For a cosmetic edit, compare the affected region and unchanged surroundings. Inspect the PDF at its **placed width**. Placing a 180 mm PDF at 90 mm halves the effective type and stroke sizes.

See the official [connector guide](https://www.drawio.com/docs/manual/connectors/connector-fixed-vs-floating/), [file format](https://www.drawio.com/docs/reference/file-format/) and [PDF export guide](https://www.drawio.com/docs/manual/export/export-to-pdf/).
