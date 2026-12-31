---
name: academic-figure
description: Design, draw, style, review or minimally revise academic figures. Use for editable method overviews in draw.io, data-driven results in Matplotlib and mixed paper panels. Select typography, sizes, colors and icons for the intended print width, match a reference or preserve an existing design during local edits.
---

# Academic figures

Start with what the reader should learn. Choose **the kind of evidence** and **the scope of change** separately for each panel. Respect explicit tool, format and scope requests. For review or planning alone, return findings or a plan.

## 1. Identify the evidence and the baseline

Find the inputs relevant to this request. Keep the following roles distinct.

- **Scientific source.** A method description, code, equations, experimental records or data table support the content. Check notation, units, conditions and caption claims against them.
- **Editable baseline.** Prefer the version the user identifies. Otherwise compare the generator, manual edits and current export. A timestamp alone does not establish authority. Preserve the original until the revision has been checked.
- **Style reference.** Identify which visual properties should transfer. A reference does not supply measurements, labels or scientific relationships unless explicitly designated as evidence.
- **Destination.** Find the intended placement width, neighboring figures and any applicable venue instructions. For drafts with no size specified, choose and disclose a working width. Verify venue-specific rules before claiming compliance.

For substantial work, state a short working brief covering the takeaway, inputs, allowed changes and fixed properties. For a small edit, identify just the target and the invariants. If a conflict would change the science or overwrite manual work, resolve it from available evidence or ask one focused question. Continue independent work. Never invent missing results.

## 2. Choose the route

Read the corresponding guide for the panel being produced. Keep an existing authoring tool when a narrow edit would otherwise require a rebuild.

| Scope | [Method or mechanism · draw.io](references/drawio.md) | [Measurement or analysis · Matplotlib](references/matplotlib.md) |
| --- | --- | --- |
| **From scratch** | Derive objects and directed relationships. Sketch the reading order and highlight the contribution. | Define the comparison, observations and metric. Compute the plotted table and choose an encoding. |
| **Match a reference** | Map grouping, geometry, type and emphasis onto the user's own graph. | Transfer type, palette and marks by series role. Determine scales and units from the experiment. |
| **Minor refinement** | Patch the selected cells and any necessary adjacent routes. | Edit the relevant artist, formatter or legend setting. Recheck coordinates and axis semantics. |

A pipeline with dimension labels is still a diagram. Any marks encoding measurements must come from data. For a **mixed figure**, plan the panels at their placed dimensions, retain separate sources and assemble vector panels with the existing manuscript or layout tools. Keep a reproducible composition step. Recheck consistency after assembly, including scale, type size, labels, reading order and color meaning.

For **multi-module methods**, follow the [layout guide](references/layouts.md) before styling. Identify which relationships determine the reading order. Pick a structure from the method, sketch the main path and reserve space for branch labels, joins and feedback. For new work, pass the matching `--structure` to the selector when one fits. The [editable examples](assets/layouts.drawio) illustrate four structures. Keep the author's existing geometry for narrow edits.

## 3. Select the visual style

For new drawings, restyling and visual review, use the [style protocol](references/style.md). Infer the reader's task from the source and choose the layout, type hierarchy, role colors and useful symbols automatically. Apply verified venue and user constraints first. For complex new figures or a publication-style review, use [published figures by reading task](references/published.md) to select a relevant precedent. Identify one transferable choice and check what it would imply in the new method. Preserve specified colors and geometry in a reference match or local edit.

Choose what readers should track across panels. Repeat its ID, mark or position. Leave routine operations neutral. Use subtle colored module fills at 25% opacity (75% transparency) or white modules on pale stage backgrounds. Keep strokes, text, arrows and icons fully opaque. Attach arrows to modules so their icons remain replaceable. Deliver editable `.drawio` source alongside the preview. If draft defaults suffice, proceed without a style questionnaire.

Run [figure_style.py](scripts/figure_style.py) for a repeatable plan. Feed its actual sizes, role mappings and settings to the renderer. Review notes and warnings. Save a shared theme next to the generator when it will be reused. For example, from this skill folder run `python3 scripts/figure_style.py routing --width-mm 85 --keys cloud edge --strict`. For a minor edit, preserve the baseline and skip global restyling.

For new quantitative comparisons, use `--view sweep` for ordered test settings or `--view parity` for two measurements on the same matched units. Use [the data checks](references/matplotlib.md#sweeps-and-paired-comparisons) before drawing. Separate a worked example, an aggregate result and a subgroup comparison in mixed figures. Make the different units of observation explicit in the caption.

## 4. Control what changes

- **New figure.** Test whether a reader can recover the main relationship or comparison from the first draft. Simplify or split a crowded figure before shrinking text. Offer alternatives when they communicate materially different interpretations.
- **Reference match.** Inspect the example at equal physical width. Extract a short list of transferable choices such as hierarchy, margins, strokes and palette by meaning. Compare the result to the reference for appearance and to the scientific source for correctness. Explain deviations needed for clarity, accessibility or scientific fidelity.
- **Local edit.** Capture a baseline render and define a small allowed region. Compare before and after at the same dimensions with the same renderer. Preserve unrelated panels, layout, scales and data. A request to match *only* a legend remains local even with a reference. Report any necessary local reflow.
- **Content updates.** If the user asks to change a relationship, condition or value, identify the affected elements and recompute dependent outputs. Test the intended difference and check everything outside it. Do not apply a visual-only equality test to an intentional change in evidence.

If supplied only a flat export, look for embedded source and nearby scripts. A cosmetic repair may be feasible. Disclose reconstruction and its limits. For precise data changes, obtain the underlying values. Keep unverified portions explicit.

## 5. Check and deliver

1. **Meaning.** Trace each path against the method or reconcile the plotted quantities, denominators, uncertainty and units with the evidence. Keep measured marks distinct from illustrative ones. Make sure the caption says only what the figure supports.
2. **Change scope.** Check the appropriate invariants above. Use the guides' read-only checks where applicable. A structural or numeric pass alone cannot verify a render.
3. **Rendering.** Open the actual export, including the assembled figure. Check [alignment and spacing](references/layouts.md#balance-spacing-and-alignment) across related rows and columns. Inspect page bounds, effective font and stroke sizes, font substitution, icon recognition, arrowheads, text and formula clipping, panel order, legends and grayscale distinctions at placement size. Fix the source and re-export affected files. If a check cannot run, state exactly what remains unverified.
4. **Handoff.** Unless a narrower output was requested, provide editable source, paper PDF with vector text and geometry where possible, and a PNG preview. Include plot inputs or their locations, dependencies and a tested rerun command. Report the changes, evidence checked, assumptions and remaining limits. Avoid modifying the manuscript unless requested.
