# Academic Figure

A Codex skill for drawing and revising figures for research papers. It uses **draw.io** for editable method diagrams and **Matplotlib** for data-driven plots. Start from a method description, match a visual reference, or make a narrow edit to an existing figure.

![HybridFlow routes a ready subtask either to a cloud model or to an edge model according to its utility and current resource use.](examples/styles/figures/wide.png)

[Editable draw.io book](examples/styles/figures/HybridFlow.drawio) · [178 mm PDF](examples/styles/figures/wide.pdf) · [85 mm PDF](examples/styles/figures/column.pdf) · [Download the project](https://github.com/Jiangwen-Dong/academic-figure-skill/archive/refs/heads/main.zip)

The example simplifies the routing decision in [HybridFlow](https://arxiv.org/abs/2512.22137). The one-column version stacks the two stages to preserve label size. Both layouts use **75% transparency on the colored module fills** and fully opaque lines, icons and text.

## Install the skill

Copy [`skills/academic-figure`](skills/academic-figure) into your project's `.agents/skills/` directory. For a fresh installation, run these commands from the project where you want to use the skill.

```sh
git clone https://github.com/Jiangwen-Dong/academic-figure-skill.git
mkdir -p .agents/skills
cp -R academic-figure-skill/skills/academic-figure .agents/skills/
```

The installed folder contains the instructions, color palettes, native icons and Python helpers. The examples and guides can stay in the clone.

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
| [Style guide](examples/styles/index.html) | Switch among six palettes and two widths, preview grayscale, copy hex values and download a single draw.io page. |
| [Workflow](docs/workflow.html) | Compare a new design, a reference match and a small revision. Download the editable diagram and plot code for each. |
| [Retrieval experiment](examples/retrieval/index.html) | Inspect a worked query and compare the two methods across 1,797 queries. |
| [Skill survey](docs/skill-survey.html) | Review the original survey of community skills. External gallery images load from their authors' sites. |

### Colors and icons

![Eight native draw.io icons for an agent, query, message, packet, time, router, edge device and cloud server.](examples/styles/figures/symbols.png)

[Editable icons](skills/academic-figure/assets/symbols.drawio) · [64 color swatches](skills/academic-figure/assets/colors.drawio) · [Color definitions](skills/academic-figure/assets/palettes.json) · [Style protocol](skills/academic-figure/references/style.md)

The diagram book contains twelve styled layouts, two pages with open slots for replacement icons, and two reference sheets. Arrows attach to the modules, so changing an icon leaves the connections in place. For your own artwork, start with the [wide](examples/styles/figures/blank-wide.drawio) or [single-column](examples/styles/figures/blank-column.drawio) template.

## Use the tools directly

The selector and source checkers use the Python 3.9+ standard library. Run from this repository's root.

```sh
python3 skills/academic-figure/scripts/figure_style.py routing \
  --keys planner dag router cloud edge --width-mm 178 \
  --palette garden --fill-opacity 25 --strict
python3 skills/academic-figure/scripts/check_drawio.py \
  examples/styles/figures/HybridFlow.drawio --strict
```

The first command prints a style plan. A fill opacity of 25 means the surface is 75% transparent. The second checks native XML and attached endpoints. Inspect the rendered page to confirm visual quality.

## Reproduce and verify

The full examples were tested with Python 3.12 and [these packages](requirements.txt). PDF previews use Poppler's `pdftoppm`. Rebuilding the framework examples also requires the `drawio` desktop command and Georgia for matching typography. Run in an isolated Python environment.

```sh
python3 -m pip install -r requirements.txt
python3 examples/styles/test_style.py
python3 examples/retrieval/test_checks.py
python3 examples/retrieval/verify.py
python3 examples/styles/build.py build/styles
```

Use a fresh output directory for each rebuild. The checks cover data and diagram structure, reference matching, edit scope, PDF widths, live text and fill opacity. The retrieval example uses the [UCI Optical Recognition of Handwritten Digits dataset](https://doi.org/10.24432/C50P49) by E. Alpaydin and C. Kaynak, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [data provenance and transformations](examples/retrieval/data/SOURCE.md).
