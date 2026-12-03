"""Run the Shannon experiments from the supplied synthetic and RWD data."""

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import auc, average_precision_score, precision_recall_curve

from shannon import MEASURES, score_pair


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BENCHMARKS = {
    "ERR": ("noise", 0.1, 20),
    "UNIQ": ("lhs_uniqueness", 1.0, 10),
    "SKEW": ("rhs_skew", 10.0, 10),
}
DISPLAY = dict(zip(MEASURES, ("g1 (Shannon)", "FI", "RFI+", "RFI′+", "SFI")))


def synthetic(source, output, alpha):
    metadata = pd.read_csv(source / "metadata.csv")
    scores = []
    for benchmark in BENCHMARKS:
        rows = metadata.loc[metadata.benchmark == benchmark]
        for row in rows.itertuples(index=False):
            table = pd.read_csv(source / row.file)
            scores.append({"file": row.file, **score_pair(table.lhs, table.rhs, alpha)})
        print(f"{benchmark}: scored {len(rows)} tables", flush=True)
    scored = metadata.merge(pd.DataFrame(scores), on="file", validate="one_to_one")
    scored.to_csv(output / "synthetic_scores.csv", index=False)

    records = []
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, (benchmark, (column, maximum, bins)) in zip(axes, BENCHMARKS.items()):
        rows = scored.loc[scored.benchmark == benchmark]
        edges = np.linspace(0, maximum, bins + 1)
        included = rows.loc[rows[column].between(0, maximum)]
        bin_index = np.minimum(np.searchsorted(edges, included[column], side="right") - 1, bins - 1)
        for i in range(bins):
            members = included.loc[bin_index == i]
            positive = members.loc[members.fd, list(MEASURES)]
            negative = members.loc[~members.fd, list(MEASURES)]
            for measure in MEASURES:
                p, q = positive[measure].mean(), negative[measure].mean()
                records.append(dict(benchmark=benchmark, variable=column, measure=measure,
                                    lower=edges[i], upper=edges[i+1], n_positive=len(positive),
                                    n_negative=len(negative), mean_positive=p, mean_negative=q,
                                    separation=p-q))
        panel = pd.DataFrame(records).query("benchmark == @benchmark")
        for measure, points in panel.groupby("measure", sort=False):
            ax.plot((points.lower + points.upper) / 2, points.separation,
                    marker=".", label=DISPLAY[measure])
        ax.set(title=benchmark, xlabel=column.replace("_", " "))
        ax.axhline(0, color="0.7", linewidth=0.8)
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("Mean positive score − mean negative score")
    axes[-1].legend()
    fig.tight_layout()
    fig.savefig(output / "sensitivity.png", dpi=180)
    plt.close(fig)
    pd.DataFrame(records).to_csv(output / "sensitivity.csv", index=False)


def real_world(source, output, alpha):
    candidates = pd.read_csv(source / "candidate_fds.csv")
    records = []
    for table, group in candidates.groupby("table", sort=False):
        data = pd.read_csv(source / "clean" / table, dtype=str, keep_default_na=False)
        for row in group.itertuples(index=False):
            left, right = data[row.lhs], data[row.rhs]
            if ((left != "") & (right != "")).sum() != row.n_complete_rows:
                raise ValueError(f"Complete row count mismatch: {table}, {row.lhs} -> {row.rhs}")
            records.append({**row._asdict(), **score_pair(left, right, alpha)})
        print(f"{table}: scored {len(group)} candidates", flush=True)
    scored = pd.DataFrame(records)
    scored.to_csv(output / "real_scores.csv", index=False)

    groups = [*scored.groupby("table", sort=False), ("pooled", scored)]
    fig, axes = plt.subplots(1, len(groups), figsize=(13, 4), sharey=True)
    metrics, curves = [], []
    for ax, (table, group) in zip(axes, groups):
        prevalence = group.label.mean()
        for measure in MEASURES:
            precision, recall, thresholds = precision_recall_curve(group.label, group[measure])
            metrics.append(dict(table=table, measure=measure, n_candidates=len(group),
                                n_positive=group.label.sum(), prevalence=prevalence,
                                pr_auc=auc(recall, precision),
                                average_precision=average_precision_score(group.label, group[measure])))
            for p, r, threshold in zip(precision, recall, np.append(thresholds, np.nan)):
                curves.append(dict(table=table, measure=measure, precision=p, recall=r, threshold=threshold))
            ax.plot(recall, precision, label=DISPLAY[measure])
        ax.axhline(prevalence, color="0.5", linestyle=":", label="Prevalence")
        ax.set(title=table, xlabel="Recall", xlim=(0, 1.02), ylim=(0, 1.03))
        ax.grid(alpha=0.2)
    axes[0].set_ylabel("Precision")
    axes[-1].legend()
    fig.tight_layout()
    fig.savefig(output / "precision_recall.png", dpi=180)
    plt.close(fig)
    pd.DataFrame(metrics).to_csv(output / "pr_auc.csv", index=False)
    pd.DataFrame(curves).to_csv(output / "precision_recall.csv", index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic-dir", type=Path, default=ROOT / "synthetic_data")
    parser.add_argument("--real-dir", type=Path, default=ROOT / "A_Data Preparation")
    parser.add_argument("--output", type=Path, default=HERE / "results")
    parser.add_argument("--alpha", type=float, default=1.0)
    parser.add_argument("--only", choices=("synthetic", "real"))
    args = parser.parse_args()
    if not np.isfinite(args.alpha) or args.alpha <= 0:
        parser.error("--alpha must be finite and positive")
    args.output.mkdir(parents=True, exist_ok=True)
    if args.only != "synthetic":
        real_world(args.real_dir, args.output, args.alpha)
    if args.only != "real":
        synthetic(args.synthetic_dir, args.output, args.alpha)


if __name__ == "__main__":
    main()
