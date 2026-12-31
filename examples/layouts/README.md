# Four layouts for method figures

[Editable draw.io book](../../skills/academic-figure/assets/layouts.drawio) · [PDF with four bookmarks](figures/layouts.pdf) · [Layout guide](../../skills/academic-figure/references/layouts.md)

The figures below use the same type and colors so you can compare their structure. Each is an original schematic with illustrative inputs. For zoom and grayscale controls, download the project and open [index.html](index.html) locally.

## 1. Overview and detail

**HybridFlow · 178 mm** &nbsp; [draw.io](figures/hybridflow.drawio) · [PDF](figures/hybridflow.pdf) · [Algorithm 1](https://arxiv.org/pdf/2512.22137)

![A task graph feeds a ready queue and a scheduler. A second panel expands the utility decision, with branches to a cloud and edge model.](figures/hybridflow.png)

Task 1 has finished. Tasks 2 and 3 are ready. Follow the heavier ring around 2 into panel b. The upper loop updates which tasks are available. The lower loop carries time and cost into the next decision. The choice of 2 is illustrative.

## 2. Offline training and online decisions

**BANDMAS · 178 mm** &nbsp; [draw.io](figures/bandmas.drawio) · [PDF](figures/bandmas.pdf) · [Section IV and Algorithm 1](https://arxiv.org/pdf/2608.00458)

![Two offline comparisons train a packet predictor. The online path ranks typed packets and tests each one against four admission conditions.](figures/bandmas.png)

The mint region groups online operations. The blue region holds the two offline comparisons for packet *p*. The dashed arrow marks the fitted predictor crossing into live use. Follow the four checks down the right side to see which failure defers a packet.

## 3. Parallel edits and a return path

**Evolving Idea Graphs · 178 mm** &nbsp; [draw.io](figures/idea-graph.drawio) · [PDF](figures/idea-graph.pdf) · [Sections 3.2–3.3 and Appendix E.2](https://arxiv.org/pdf/2605.04922v2)

![The same five nodes appear on each side of three parallel edits. Two new links appear on the right. A commit decision either produces a proposal or starts the next round.](figures/idea-graph.png)

The numbered nodes hold their positions. Compare the new support link S (3 → 1) and dependency D (5 → 4) across the snapshots. The third role skips this round. The lower row runs right to left, starting from the updated graph.

## 4. A graph mapped to an expert team

**S-DAG · 85 mm** &nbsp; [draw.io](figures/s-dag.drawio) · [PDF](figures/s-dag.pdf) · [Figure 2 and Algorithm 1](https://arxiv.org/pdf/2511.06727)

<img src="figures/s-dag.png" width="430" alt="A five-subject grid becomes a four-subject directed graph. The matched team repeats the selected graph with experts A through D.">

The grid shows candidate connections between distinct subjects. Here the model retains A–D. Follow both routes to D in the selected graph, then find them again in the expert team. The repeated letters preserve the mapping in grayscale.

## Reuse a layout

The [published figure guide](../../skills/academic-figure/references/published.md) explains how these examples adapt color, object tracking, phase boundaries and feedback from peer-reviewed work. The method links above identify the scientific sources for the examples.

Open a copy of the appropriate draw.io page and replace the example relationships with the ones in your method. Move the parent module to keep its labels, icon and attached arrows together. Check the line bends after moving it. To generate the examples from scratch, see the [build instructions](../../README.md#reproduce-and-verify).

For [spacing and alignment](../../skills/academic-figure/references/layouts.md#balance-spacing-and-alignment), follow the shared edges first. In HybridFlow the two inputs to each decision occupy matching columns. In BANDMAS the tests and their outcomes share row centers. The checks in [test_layouts.py](test_layouts.py) read the exported coordinates to verify these relationships.
