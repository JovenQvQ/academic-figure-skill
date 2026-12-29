"""Deterministic retrieval example. See data/SOURCE.md for attribution and protocol."""
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SIZES = (5, 10, 20, 40, 80, 160)
METHODS = ("sample", "sum")
FILES = {
    "optdigits.tra": (3823, "e1b683cc211604fe8fd8c4417e6a69f31380e0c61d4af22e93cc21e9257ffedd"),
    "optdigits.tes": (1797, "6ebb3d2fee246a4e99363262ddf8a00a3c41bee6014c373ed9d9216ba7f651b8"),
}


def inputs():
    tables = []
    with ZipFile(DATA / "optdigits.zip") as archive:
        for name, (n, expected) in FILES.items():
            raw = archive.read(name)
            if sha256(raw).hexdigest() != expected:
                raise ValueError(f"Unexpected bytes for {name}")
            table = np.loadtxt(BytesIO(raw), dtype=np.int32, delimiter=",")
            if table.shape != (n, 65):
                raise ValueError(f"Unexpected shape for {name}")
            tables.append(table)
    return tables[0][:, :64], tables[1][:, :64], tables[1][:, 64]


def coarse(features, method):
    blocks = features.reshape(-1, 4, 2, 4, 2)
    if method == "sum":
        return blocks.sum((2, 4), dtype=np.int32).reshape(-1, 16)
    if method == "sample":
        return blocks[:, :, 0, :, 0].reshape(-1, 16)
    raise ValueError(method)


def distance(x, y):
    # Squared Euclidean distance, calculated in integers for exact ties.
    return (x*x).sum(1)[:, None] + (y*y).sum(1) - 2 * (x @ y.T)


def evaluate(queries, gallery):
    """Return [method, k, query] counts and one worked query's top-five IDs."""
    hits = np.empty((len(METHODS), len(SIZES), len(queries)), dtype=np.int16)
    example = {}
    for start in range(0, len(queries), 128):
        q = queries[start:start+128]
        full = distance(q, gallery)
        truth = np.argsort(full, axis=1, kind="stable")[:, :5]
        for i, method in enumerate(METHODS):
            d = distance(coarse(q, method), coarse(gallery, method))
            nearest = np.argsort(d, axis=1, kind="stable")[:, :max(SIZES)]
            for j, k in enumerate(SIZES):
                ids = nearest[:, :k]
                scores = np.take_along_axis(full, ids, axis=1)
                # Use training row ID for a tie, even if the coarse order differs.
                order = np.lexsort((ids, scores), axis=1)[:, :5]
                top = np.take_along_axis(ids, order, axis=1)
                count = (top[:, :, None] == truth[:, None, :]).any(axis=2).sum(axis=1)
                # An exact top-five item survives reranking iff it entered the shortlist.
                covered = (ids[:, :, None] == truth[:, None, :]).any(axis=2).sum(axis=1)
                np.testing.assert_array_equal(count, covered)
                hits[i, j, start:start+len(q)] = count
                if start == 0 and k == 40:
                    example[method] = top[5].tolist()
                    example["truth"] = truth[5].tolist()
    if (np.diff(hits, axis=1) < 0).any() or hits.min() < 0 or hits.max() > 5:
        raise ValueError("Inconsistent recall for nested shortlists")
    return hits, example


def save(hits, digits, output):
    output.mkdir(parents=True, exist_ok=True)
    with (output / "per_query.csv").open("w", newline="") as stream:
        rows = csv.writer(stream, lineterminator="\n")
        rows.writerow(["query_id", "digit"] + [f"{m}_{k}" for m in METHODS for k in SIZES])
        for idx, digit in enumerate(digits):
            rows.writerow([idx, digit, *hits[:, :, idx].ravel()])
    with (output / "summary.csv").open("w", newline="") as stream:
        rows = csv.writer(stream, lineterminator="\n")
        rows.writerow(["method", "k", "digit", "queries", "hits", "slots", "recall_pct"])
        for i, method in enumerate(METHODS):
            for j, k in enumerate(SIZES):
                for group in (["all", *range(10)] if k == 40 else ["all"]):
                    vals = hits[i, j] if group == "all" else hits[i, j, digits == group]
                    count, total = int(vals.sum()), 5 * len(vals)
                    rows.writerow([method, k, group, len(vals), count, total, 100 * count / total])


if __name__ == "__main__":
    gallery, queries, digits = inputs()
    hits, example = evaluate(queries, gallery)
    save(hits, digits, DATA)
    print("Top five for query 5 at k=40, zero-based row IDs:", example)
    for method, counts in zip(METHODS, hits):
        print(method, np.round(20 * counts.mean(axis=1), 2))
