# Reading published figures

Use one reference for the reader's task, then check it against the scientific source. These observations come from nine peer-reviewed papers. The examples below interpret individual figures. Venue requirements belong to the current author instructions.

## Choose what to transfer

1. **Write the question.** For example, “Which links changed?” or “Does the advantage hold for each group?” Find a figure answering that kind of question. A topical match alone is weak evidence of a good layout.
2. **Read the image and caption together.** Locate the actual publication and figure number. Identify one repeated object, what its position or appearance means, and how a reader checks the conclusion. Distinguish measured results from a worked illustration. For a new search, open the paper itself and inspect the rendered page before making visual claims.
3. **Apply the smallest useful change.** Keep the source relationships, measurements and user preferences. When changing emphasis, try a neutral intermediate stage before adding another color. For a constrained reference match, transfer only the requested properties.
4. **Test the change.** Name a concrete failure the viewer should now be able to detect. Compare the old and new versions at the same physical width. Check grayscale, the longest label and the narrowest path. State the paper and figure number whenever describing an observed design choice.

## Explaining a method

| Published example | What the figure does | How to apply it |
| --- | --- | --- |
| Vaswani et al., [Attention Is All You Need, Fig. 1](https://proceedings.neurips.cc/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf#page=3), NeurIPS 2017 | The encoder and decoder reuse operation colors. Repetition counts sit outside the blocks, while bypasses go around their edges. | Use a consistent appearance for the same operation. Keep bypasses separate from the main path. Show a count only if the method establishes it. |
| Gao and Ji, [Graph U-Nets, Fig. 2](https://proceedings.mlr.press/v97/gao19a/gao19a.pdf#page=4), ICML 2019 | Node positions persist across graph views, with an inset recording which positions survive pooling. | Keep the shared coordinates fixed for a graph edit. When nodes disappear, make the retained set explicit. Positions should only encode movement if movement is part of the method. |
| Jumper et al., [Highly accurate protein structure prediction with AlphaFold, Fig. 1e](https://www.nature.com/articles/s41586-021-03819-2.pdf#page=2), Nature 2021 | Representation diagrams repeat on either side of a computation. A labeled recycling path lies below the forward flow. | Separate information being passed from operations on it. Give a return path a named payload, destination and update time. A feedback loop alone does not justify a fixed number of iterations. |
| He et al., [Masked Autoencoders Are Scalable Vision Learners, Fig. 1](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1), CVPR 2022 | Image patches and token strips show what reaches each of two neutral processing blocks. | Show a real input and an intermediate representation when they explain what the operation keeps. Generate measured cells from data. Give an illustrative feature vector no numerical scale. |
| Ouyang et al., [Training language models to follow instructions with human feedback, Fig. 2](https://proceedings.neurips.cc/paper_files/paper/2022/file/b1efde53be364a73914f58805a001731-Paper-Conference.pdf#page=4), NeurIPS 2022 | The authors separate three training stages and explicitly define a special arrow color for training data. | Distinguish the phases and label the boundary crossing. A frozen model, supervision and runtime data are different kinds of transfer. Name the one the method actually uses. |
| Zhou et al., [Mixture-of-Experts with Expert Choice Routing, Fig. 1](https://proceedings.neurips.cc/paper_files/paper/2022/file/2f00ecd787b432c1d36f3de9800728eb-Paper-Conference.pdf#page=2), NeurIPS 2022 | Repeated token, router and expert marks make alternative routing mechanisms comparable. | Repeat an item ID across representations. For a worked route, identify the selected item without implying the same choice is made on every run. |
| Hollmann et al., [Accurate predictions on small data with a tabular foundation model, Fig. 1a–b](https://www.nature.com/articles/s41586-024-08328-6.pdf#page=2), Nature 2025 | Light backgrounds distinguish pretraining and use. A second panel expands an example table into model operations and output. | Reserve the pale background for the phase and keep common operations white. Repeat an ID or panel reference at the expansion point. |

## Comparing measured results

| Published example | What the figure does | How to apply it |
| --- | --- | --- |
| Tan and Le, [EfficientNet, Fig. 1](https://proceedings.mlr.press/v97/tan19a/tan19a.pdf#page=1), ICML 2019 | Distinct paths and markers compare accuracy versus model size. Short labels identify individual models near the marks. | Prefer direct labels for a few separated curves. Use marker shape and line style in addition to hue. Check collisions where curves approach one another. |
| Hollmann et al., [TabPFN, Fig. 4b–c](https://www.nature.com/articles/s41586-024-08328-6.pdf#page=5), Nature 2025 | Per-dataset points sit on common scales against an equality line. Other panels compare performance as time changes. | For matched groups, use identical axis limits and a square plotting area. Use a separate plot for the budget sweep. Keep repeated-run intervals and significance claims specific to their own evidence. |
| Simhadri et al., [Results of the Big ANN competition, Fig. 4 and Table 3](https://papers.nips.cc/paper_files/paper/2025/file/63092d79154adebd7305dfd498cbff70-Paper-Datasets_and_Benchmarks_Track.pdf#page=7), NeurIPS 2025 | The plot shows throughput against recall. The nearby table reports throughput subject to a recall threshold. | Pair a sweep with a measured operating point. Preserve the definition of the budget. A shortlist length is a count and provides no timing measurement. |

## Apply the lessons to the templates

In the [editable book](../assets/layouts.drawio), trace task 2 from the graph into the queue and the expanded executor. Follow the fitted model across the offline boundary in BANDMAS. In Evolving Idea Graphs, compare the new S and D links using their endpoints even without color. In S-DAG, check that the selected graph and the expert team have the same directed edges and that E has no assigned expert.

In the [retrieval example](https://github.com/Jiangwen-Dong/academic-figure-skill/tree/main/examples/retrieval), one worked query explains the mechanism, a sweep shows the measured budgets and a parity plot tests whether the direction holds in each digit group. A point above the diagonal describes one group average. A separate paired analysis is needed to see how many individual queries lost neighbors.
