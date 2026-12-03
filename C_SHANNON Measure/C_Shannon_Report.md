# Shannon Measures for Approximate Functional Dependencies

DSC5003 Research Paper Replication · Member C

## 1. Objective and scope

We implement the five Shannon measures defined in Sections IV-C and IV-E of Parciak et al. [1]. Following Sections V and VI, we test how well each measure distinguishes dependency from independence under controlled changes and how well it ranks annotated dependencies in real data. For a candidate X → Y, a higher score indicates that Y is more nearly determined by X.

## 2. Scoring and implementation

Let C = H(Y | X), M = H(Y), and E be the expected conditional entropy after uniformly permuting Y while preserving both marginal distributions. The formulas below use entropy in bits.

| Measure | Definition |
| --- | --- |
| g₁ˢ | max(1 − C, 0) |
| FI | 1 − C/M |
| RFI+ | max(E − C, 0)/M |
| RFI′+ | max(E − C, 0)/E |
| SFI | FI after adding α to every cell in the observed-domain cross product |

The Python implementation computes entropy from counts. For RFI+ and RFI′+, the joint cell count after permutation follows a hypergeometric distribution with the observed margins. Summing expected cell contributions and grouping equal marginal frequencies gives the permutation expectation. SFI accounts for unobserved cells analytically. This experiment uses add-one smoothing (α = 1).

Each candidate is evaluated on rows where both attributes are present. A unique left-hand side or constant right-hand side receives a score of 1. We validated the implementation on small examples by enumerating permutations and comparing the SFI calculation with an explicitly expanded smoothed table.

## 3. Synthetic sensitivity analysis

ERR, UNIQ and SKEW each contain 5,000 tables with candidate lhs → rhs. Positive tables begin with a dependency and receive noise. Negative tables are generated with independent columns. For each bin, separation equals the mean positive score minus the mean negative score.

ERR uses 20 equal bins on [0, 0.1]. UNIQ uses 10 on [0, 1], and SKEW uses 10 on [0, 10]. The first UNIQ bin is empty. The 42 SKEW tables with skew greater than 10 remain in the per-table score file and fall outside the plotted range.

![Figure C1. Separation by error rate, left-hand-side uniqueness and right-hand-side skew.](results/sensitivity.png)

*Figure C1. Separation by error rate, left-hand-side uniqueness and right-hand-side skew.*

| Measure | ERR | UNIQ | SKEW |
| --- | --- | --- | --- |
| g₁ˢ | 0.843 | 0.724 | 0.529 |
| FI | 0.201 | 0.158 | 0.295 |
| RFI+ | 0.207 | 0.163 | 0.302 |
| RFI′+ | 0.907 | 0.948 | 0.964 |
| SFI | 0.002 | 0.004 | 0.007 |

Table C1. Unweighted mean separation across bins containing both positive and negative samples.

RFI′+ achieved the highest mean separation in all three sweeps. Its separation decreased from 0.995 to 0.819 across the ERR bins and reached 0.839 in the highest-uniqueness UNIQ bin. SFI showed little separation in all three sweeps at α = 1.

## 4. Real-world ranking

TSA Claims contributes 142 candidates and two positives. DBLP contributes 610 candidates and two positives. The candidate list excludes exact dependencies and pairs with zero complete rows. We compute PR-AUC by trapezoidal integration and report average precision separately. The pooled positive prevalence is 4/752 (0.53%).

![Figure C2. Precision–recall curves for both tables and for all 752 candidates pooled.](results/precision_recall.png)

*Figure C2. Precision–recall curves for both tables and for all 752 candidates pooled.*

| Measure | TSA Claims | DBLP | Pooled |
| --- | --- | --- | --- |
| g₁ˢ | 1.0000 | 0.0567 | 0.3424 |
| FI | 1.0000 | 0.0487 | 0.0991 |
| RFI+ | 1.0000 | 0.1815 | 0.6710 |
| RFI′+ | 1.0000 | 1.0000 | 0.9437 |
| SFI | 1.0000 | 0.0035 | 0.5038 |

Table C2. Trapezoidal PR-AUC by table and on pooled candidates.

RFI′+ ranks both positives first within each table. In the pooled ranking, a DBLP negative outranks the second TSA positive, putting the four positives at ranks 1, 2, 3 and 5. Pooled PR-AUC is 0.94375 and average precision is 0.95000.

## 5. Discussion and reproducibility

RFI′+ led the Shannon measures in both experiments. The original study also found that it performed best among Shannon measures on its larger RWD− benchmark, with PR-AUC of 0.971. Our experiment uses two source tables and four positives, so individual rank changes can substantially affect the pooled result.

From the project root, install the dependencies in C_SHANNON Measure/requirements.txt and run the following command. The runner exports the candidate scores, sensitivity statistics, precision–recall coordinates and figures.

```powershell
python "C_SHANNON Measure/run_experiments.py"
```

## Reference

[1] Parciak et al. (2025). Measuring approximate functional dependencies: a comparative study. The VLDB Journal, 34, Article 56. https://arxiv.org/abs/2312.06296
