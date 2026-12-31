# Academic Figure

A Codex skill for drawing and revising figures for research papers. It uses **draw.io** for editable method diagrams and **Matplotlib** for data-driven plots. Start from a method description, match a visual reference, or make a narrow edit to an existing figure.

![Three roles read a frozen idea graph. Two edits merge into an updated graph. The decision after re-encoding either produces a proposal or starts another round.](examples/layouts/figures/idea-graph.png)

[Preview all four](examples/layouts/README.md) · [Editable draw.io book](skills/academic-figure/assets/layouts.drawio) · [Four-page PDF](examples/layouts/figures/layouts.pdf) · [Download the project](https://github.com/Jiangwen-Dong/academic-figure-skill/archive/refs/heads/main.zip)

In this example from [Evolving Idea Graphs](https://arxiv.org/pdf/2605.04922v2), the five nodes stay in place across the two snapshots. The dashed links show exactly what changed. The bottom path shows when another round begins.

## Learn from published figures

The [nine-paper guide](skills/academic-figure/references/published.md) pairs specific figures from NeurIPS, ICML, CVPR and Nature with design decisions. Use it to decide when to follow one example through a pipeline, distinguish training from inference, preserve positions across graph edits or compare matched measurements.

![A worked digit query followed by a shortlist sweep and ten paired digit-group recall estimates.](examples/retrieval/study/figure.png)

The [retrieval study](examples/retrieval/README.md) combines an editable draw.io panel and two Matplotlib plots. Both methods use the same 1,797 test queries. At 40 candidates, block sums gave higher mean recall in each digit group, while 163 individual queries recovered fewer neighbors.

[Paper PDF](examples/retrieval/study/figure.pdf) · [Editable panel a](examples/retrieval/study/method.drawio) · [Plot code](examples/retrieval/study_plot.py) · [Source counts](examples/retrieval/data/summary.csv)

## Choose a layout

The [layout gallery](examples/layouts/README.md) shows four ways to organize a method. These are original schematics based on the linked papers. Task numbers, packet sets, graph states and subject assignments are illustrative. The colored module fills use **75% transparency** with fully opaque lines, icons and text.

| Method and width | What the reader can trace | Editable source and preview |
| --- | --- | --- |
| [HybridFlow](https://arxiv.org/pdf/2512.22137) · 178 mm | Follow the task scheduler, then expand one execution to see how the budget changes the routing decision. | [draw.io](examples/layouts/figures/hybridflow.drawio) · [PDF](examples/layouts/figures/hybridflow.pdf) |
| [BANDMAS](https://arxiv.org/pdf/2608.00458) · 178 mm | Follow offline replay into a frozen predictor, then trace the four live admission checks. | [draw.io](examples/layouts/figures/bandmas.drawio) · [PDF](examples/layouts/figures/bandmas.pdf) |
| [Evolving Idea Graphs](https://arxiv.org/pdf/2605.04922v2) · 178 mm | Compare two graph states across parallel edits, a merge and a commit decision. | [draw.io](examples/layouts/figures/idea-graph.drawio) · [PDF](examples/layouts/figures/idea-graph.pdf) |
| [S-DAG](https://arxiv.org/pdf/2511.06727) · 85 mm | Track subject identities from a connectivity grid to a directed graph and a matching team of experts. | [draw.io](examples/layouts/figures/s-dag.drawio) · [PDF](examples/layouts/figures/s-dag.pdf) |

See the [layout guide](skills/academic-figure/references/layouts.md) for choosing a structure and adapting it to the available width. For a simpler routing example with six palettes, open the [style book](examples/styles/figures/HybridFlow.drawio) or compare the [wide](examples/styles/figures/wide.pdf) and [single-column](examples/styles/figures/column.pdf) PDFs.

## Install the skill

Copy [`skills/academic-figure`](skills/academic-figure) into your project's `.agents/skills/` directory. For a fresh installation, run these commands from the project where you want to use the skill.

```sh
git clone https://github.com/Jiangwen-Dong/academic-figure-skill.git
mkdir -p .agents/skills
cp -R academic-figure-skill/skills/academic-figure .agents/skills/
```

The installed folder contains the instructions, four editable layouts, color palettes, native icons and Python helpers. The galleries and build scripts can stay in the clone.

## Try it

**Draw a framework**

> Use $academic-figure to turn the method section into an editable 178 mm overview. Show the training and inference paths separately. Deliver the draw.io source, a PDF and a preview.

**Match a reference**

> Use $academic-figure to match the typography and grouping of my reference PDF. Keep the module names and arrows from my method. Use light fills and check the result in grayscale.

**Revise one detail**

> Use $academic-figure to rename the reranker and update its caption. Preserve the other labels, layout, connectors and plotted values.

For a quantitative figure, include the experimental data, metric definitions and evaluation conditions. The [retrieval example](examples/retrieval) demonstrates how to check the plotted values, revise just two labels and compare before and after.

## Explore the examples

Open the HTML files locally after downloading the project. They work without a build step.

| File | What to try |
| --- | --- |
| [Published figures](skills/academic-figure/references/published.md) | Read nine papers by figure number and identify the design choice that transfers to your own evidence. |
| [Layout gallery](examples/layouts/index.html) | Switch among four structures, trace an example in grayscale and download individual draw.io pages. |
| [Style guide](examples/styles/index.html) | Switch among six palettes and two widths, preview grayscale, copy hex values and download a single draw.io page. |
| [Workflow](docs/workflow.html) | Compare a new design, a reference match and a small revision. Download the editable diagram and plot code for each. |
| [Retrieval experiment](examples/retrieval/index.html) | Inspect a worked query and compare the two methods across 1,797 queries. |
| [Skill survey](docs/skill-survey.html) | Review the original survey of community skills. External gallery images load from their authors' sites. |

### Colors and icons

![Eight native draw.io icons for an agent, query, message, packet, time, router, edge device and cloud server.](examples/styles/figures/symbols.png)

[Editable icons](skills/academic-figure/assets/symbols.drawio) · [64 color swatches](skills/academic-figure/assets/colors.drawio) · [Color definitions](skills/academic-figure/assets/palettes.json) · [Style protocol](skills/academic-figure/references/style.md)

The [style book](examples/styles/figures/HybridFlow.drawio) contains twelve styled layouts, two pages with open slots for replacement icons, and two reference sheets. Arrows attach to the modules, so changing an icon leaves the connections in place. For your own artwork, start with the [wide](examples/styles/figures/blank-wide.drawio) or [single-column](examples/styles/figures/blank-column.drawio) template.

## Use the tools directly

The selector and source checkers use the Python 3.9+ standard library. Run from this repository's root.

```sh
python3 skills/academic-figure/scripts/figure_style.py routing --structure overview-detail \
  --keys planner dag router cloud edge --width-mm 178 \
  --palette garden --fill-opacity 25 --strict
python3 skills/academic-figure/scripts/check_drawio.py \
  skills/academic-figure/assets/layouts.drawio --strict
python3 skills/academic-figure/scripts/figure_style.py comparison \
  --view parity --keys sample sum --width-mm 76 --strict
```

The first command prints a style plan with the suggested layout, draw.io file and page ID. A fill opacity of 25 means the surface is 75% transparent. The second checks native XML and attached endpoints. The third plans a comparison where the first key supplies x and the second supplies y. Use `--view sweep` for a series of test settings. Inspect the rendered page to confirm visual quality.

## Reproduce and verify

The full examples were tested with Python 3.12 and [these packages](requirements.txt). PDF previews use Poppler's `pdftoppm`. Rebuilding the method panels also requires the `drawio` desktop command. The four templates use Georgia and the retrieval study uses Arial. Run in an isolated Python environment.

```sh
python3 -m pip install -r requirements.txt
python3 examples/layouts/test_layouts.py
python3 examples/styles/test_style.py
python3 examples/retrieval/test_checks.py
python3 examples/retrieval/verify.py
python3 examples/retrieval/study.py build/study
python3 examples/layouts/build.py build/layouts
python3 examples/styles/build.py build/styles
```

Use a fresh output directory for each rebuild. The checks cover data and diagram structure, reference matching, edit scope, PDF widths, live text and fill opacity. The retrieval example uses the [UCI Optical Recognition of Handwritten Digits dataset](https://doi.org/10.24432/C50P49) by E. Alpaydin and C. Kaynak, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [data provenance and transformations](examples/retrieval/data/SOURCE.md).
