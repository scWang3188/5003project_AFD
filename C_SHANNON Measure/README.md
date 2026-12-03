# C · Shannon AFD Measures

[中文 README](README.md)

This module implements the five Shannon measures for approximate functional dependencies (AFDs) in Sections IV-C and IV-E and reproduces the corresponding experiments in Sections V and VI. The real-data evaluation uses TSA Claims and DBLP, two tables from the original benchmark. [Parciak et al., *Measuring Approximate Functional Dependencies: A Comparative Study*](https://arxiv.org/html/2312.06296)

## Run the experiments

Use Python 3.10 or later. Run these commands from the project root.

```powershell
python -m pip install -r "C_SHANNON Measure/requirements.txt"
python "C_SHANNON Measure/run_experiments.py"
```

Use `--only synthetic` or `--only real` to run one experiment. The runner reads from the adjacent `synthetic_data` and `A_Data Preparation` directories and writes to this module’s `results` directory. Use `--output` to choose another destination.

## Scoring

Let `C = H(Y|X)`, `M = H(Y)`, and `E = Eπ[H(Yπ|X)]`, where π uniformly permutes the right-hand-side values. Entropies are expressed in bits.

| Measure | Formula |
| --- | --- |
| g₁ˢ | max(1 − C, 0) |
| FI | 1 − C/M |
| RFI+ | max(E − C, 0)/M |
| RFI′+ | max(E − C, 0)/E |
| SFI | FI after adding α to each cell in the cross product of observed column values |

The RFI implementation computes the permutation expectation from hypergeometric cell-count distributions and groups equal marginal frequencies. SFI accounts for unobserved cells through their combined entropy contribution. The experiment uses add-one smoothing (α = 1), configurable with `--alpha`. Each candidate is scored on rows where both attributes are present. A unique left-hand side or a constant right-hand side receives a score of 1 under the benchmark convention.

## Outputs

| File | Contents |
| --- | --- |
| [synthetic_scores.csv](results/synthetic_scores.csv) | Metadata and five scores for each of the 15,000 synthetic tables |
| [sensitivity.csv](results/sensitivity.csv), [sensitivity.png](results/sensitivity.png) | Binned results and curves for ERR, UNIQ, and SKEW. Separation is the mean positive score minus the mean negative score in a bin. Bins missing either class retain their sample counts and have a blank separation value. |
| [real_scores.csv](results/real_scores.csv) | Labels and five scores for the 752 real-world candidate column pairs |
| [pr_auc.csv](results/pr_auc.csv) | Per-table and pooled trapezoidal PR-AUC, average precision, and positive prevalence |
| [precision_recall.csv](results/precision_recall.csv), [precision_recall.png](results/precision_recall.png) | Precision–recall coordinates and curves |

## Synthetic results

| Measure | ERR | UNIQ | SKEW |
| --- | ---: | ---: | ---: |
| g₁ˢ | 0.843 | 0.724 | 0.529 |
| FI | 0.201 | 0.158 | 0.295 |
| RFI+ | 0.207 | 0.163 | 0.302 |
| RFI′+ | 0.907 | 0.948 | 0.964 |
| SFI | 0.002 | 0.004 | 0.007 |

Each value is the unweighted mean separation across bins containing both classes. RFI′+ achieved the highest mean separation in all three experiments. Its ERR separation fell from 0.995 in the lowest-error bin to 0.819 in the highest-error bin. Its separation was 0.839 in the highest-uniqueness bin. With α = 1, SFI showed little separation across all three experiments.

The first UNIQ bin was empty. The 42 SKEW tables with skew above 10 retain their individual scores. The SKEW curve covers the benchmark’s specified range of [0, 10].

## Real-world results

| Measure | TSA Claims | DBLP | Pooled |
| --- | ---: | ---: | ---: |
| g₁ˢ | 1.0000 | 0.0567 | 0.3424 |
| FI | 1.0000 | 0.0487 | 0.0991 |
| RFI+ | 1.0000 | 0.1815 | 0.6710 |
| RFI′+ | 1.0000 | 1.0000 | 0.9438 |
| SFI | 1.0000 | 0.0035 | 0.5038 |

RFI′+ achieved the highest pooled PR-AUC, consistent with the original study’s ranking of the Shannon measures on its larger RWD− candidate set. Each table contains two positive candidates. Pooling all 752 candidates places a DBLP negative ahead of the second TSA positive, yielding positive ranks of 1, 2, 3, and 5 and a pooled PR-AUC of 0.94375.
