# How many neighbors survive a shortlist?

![An 8 by 8 digit becomes two 4 by 4 descriptors. A sweep shows recall at six shortlist sizes. Ten points compare the descriptors within digit groups.](study/figure.png)

[178 mm vector PDF](study/figure.pdf) · [Edit panel a in draw.io](study/method.drawio) · [Plot panels b and c](study_plot.py) · [Build the figure](study.py) · [Compare the editing workflows locally](index.html)

## Read the figure

**a · One query.** Each route compresses the same 8 × 8 digit into 16 features. One sums the four cells in each 2 × 2 block. The other keeps the top-left cell. Each method selects 40 of 3,823 gallery items, then uses the original 64 features to rerank its own shortlist and return five items.

Query ID 5 is the sixth test item. The numbers below the returned digits are their ranks in a full 64-feature search. Block sums return ranks **1, 2, 3, 4, 5**. Sampling returns **2, 3, 5, 10, 13**. Gray tiles fall outside the exact top five. Matching the digit label alone earns no credit. All searches use squared Euclidean distance and break ties by gallery row.

**b · All 1,797 queries.** Recall@5 is the fraction of the five exact neighbors returned. The horizontal axis doubles at each step. At 40 candidates, block sums recovered 8,156 of 8,985 possible neighbors (90.8%) and top-left sampling recovered 6,795 (75.6%). These results describe the fixed test split. Shortlist size counts candidates and provides no measurement of runtime.

**c · Ten digit groups.** A point above the diagonal means higher mean recall for block sums within that group. All ten groups show this pattern. For individual queries, block sums recovered more neighbors on **919**, the same number on **715** and fewer on **163**. The [paired analysis](paired/figure.pdf) shows that distribution.

[Summary counts](data/summary.csv) · [Per-query results](data/per_query.csv) · [Paired counts](paired/counts.csv) · [Experiment](experiment.py)

## Adapt the design

The [published figure guide](../../skills/academic-figure/references/published.md) explains the design choices. [MAE, Fig. 1](https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf#page=1) motivates showing the input and its intermediate representations. [EfficientNet, Fig. 1](https://proceedings.mlr.press/v97/tan19a/tan19a.pdf#page=1) places labels near the marks. [TabPFN, Fig. 4b](https://www.nature.com/articles/s41586-024-08328-6.pdf#page=5) compares matched observations with a line of equality.

- Use the two method colors consistently in panels a and b. Each tile is a native group in draw.io. Its cell color blends from white toward the method color or neutral ink, with weight `0.055 + 0.945 × value / maximum`. The maximum is 16 for original and sampled cells and 64 for block sums.
- Keep the k = 40 reference aligned with the worked example. For a new dataset, regenerate the tiles, ranks, points and labels together.
- In panel c, keep identical units and bounds on both axes. Put the group labels beside their points. If labels collide, move the labels and retain the data coordinates.

## Reproduce

From the repository root, install the [dependencies](../../requirements.txt) and make Arial, draw.io Desktop and Poppler’s `pdftoppm` available. Use a fresh output folder.

```sh
python3 examples/retrieval/verify.py
python3 examples/retrieval/study.py build/study
```

Verification recomputes all 21,564 query outcomes from the bundled data. The build writes the editable method, separate plot panels and assembled PDF and PNG. Use `--source-only` to generate only the draw.io file. Keep manual edits in a separate copy.

To reassemble a manually edited panel, keep the outer page and its dimensions intact. For example, save a copy as `edited.drawio` and run `python3 examples/retrieval/study.py build/edited --method edited.drawio`. This copies the source into the new folder and redraws the quantitative panels from the same data. Check the edited labels and ranks against the original if the changes are cosmetic.

Data adapted from E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [source and transformation notes](data/SOURCE.md).
