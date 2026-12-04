# Track 2 · Member B · Synthetic Data Generation and VIOLATION Measures

This folder holds member B's code and results for our group reproduction of *Measuring Approximate Functional Dependencies: A Comparative Study* (Parciak et al., ICDE 2024). Part B has four tasks:

1. Generate the synthetic benchmarks ERR, UNIQ and SKEW.
2. Implement the four VIOLATION measures ρ, g2, g3 and g′3.
3. Run the sensitivity analysis on the synthetic benchmarks.
4. Compute AFD scores and PR-AUC on the real-world benchmark (RWD).

All code is in Jupyter notebooks written for Google Colab.

## Folder structure

```
B_VIOLATION_Measure/
├── README.md                                this file
├── code/
│   ├── B_SyntheticData_VIOLATION.ipynb      task 1
│   ├── B_VIOLATION_Sensitivity_RWD.ipynb    tasks 2 to 4
│   └── B_Report_Checks.ipynb                two extra checks used in the report
└── result/                                  exported figures
    └── tables/                              CSV results
```

## Notebooks

| Notebook | What it does | Upload | Download |
| --- | --- | --- | --- |
| `B_SyntheticData_VIOLATION.ipynb` | Task 1: generates 15,000 tables with seed 42 | nothing | `synthetic_data.zip`: the tables, `metadata.csv` and `README.txt` |
| `B_VIOLATION_Sensitivity_RWD.ipynb` | Tasks 2 to 4: measures, sensitivity analysis, RWD scores and PR-AUC | `synthetic_data.zip` | `part_b_results.zip`: 4 CSV files and 3 figures, each as PNG and SVG |
| `B_Report_Checks.ipynb` | Compares our synthetic data with the authors' released benchmark, and explains the g2 tie on relation R2 | the two notebooks above | `part_b_checks.zip`: 9 CSV files and 1 figure, as PNG and SVG |

`B_Report_Checks.ipynb` does not copy the generator, the measures or the sensitivity analysis. It reads the other two notebooks and runs their code cells, so it checks exactly the code that they run.

## Requirements

- Google Colab. The notebooks use only packages that Colab already has (NumPy, pandas, matplotlib, scikit-learn and tqdm), so nothing needs to be installed.
- Internet access. `B_VIOLATION_Sensitivity_RWD.ipynb` and `B_Report_Checks.ipynb` use `git` to fetch data from the [paper repository](https://github.com/UHasselt-DSI-Data-Systems-Lab/paper-afd-comparative-study), pinned to commit 890ea16.
- We also ran all three notebooks locally with Python 3.12, pandas 3.1, NumPy 2.5 and scikit-learn 1.9, and `B_Report_Checks.ipynb` also with Python 3.9, pandas 1.5.2, NumPy 1.23.5 and scikit-learn 1.1.3.

## How to run

In Colab, open a notebook and choose **Runtime → Run all**. When the upload button appears, click **Choose Files** and select the files listed below. Run the notebooks in this order:

1. `B_SyntheticData_VIOLATION.ipynb`: no upload. It downloads `synthetic_data.zip` (about 261 MiB) at the end. It takes about 2 minutes on our machine. The overview figure (`fig_synthetic_overview.png` and `.svg`) is not downloaded automatically; take it from Colab's file panel if you need it.
2. `B_VIOLATION_Sensitivity_RWD.ipynb`: upload `synthetic_data.zip`. It fetches the 10 RWD relations, `ground_truth.csv` and the authors' `measures.py`, and downloads `part_b_results.zip` at the end. It takes about 1 minute on our machine, plus the upload.
3. `B_Report_Checks.ipynb` (optional): upload `B_SyntheticData_VIOLATION.ipynb` and `B_VIOLATION_Sensitivity_RWD.ipynb`. It regenerates the synthetic data with seeds 42 and 43, fetches the authors' released benchmark and downloads `part_b_checks.zip` at the end. It takes about 3.5 minutes on our machine, including a download of about 300 MB.

Members C and D measure the same `synthetic_data.zip` with their own measures. Share this one file instead of regenerating it, so that everybody uses exactly the same tables.

## Synthetic data

The synthetic tables are not stored in this repository: the 15,000 tables take about 600 MiB, and `synthetic_data.zip` about 261 MiB, more than GitHub's 100 MiB file limit. `B_SyntheticData_VIOLATION.ipynb` regenerates them with seed 42 (see Reproducibility). Unzipping `synthetic_data.zip` gives a `synthetic_data/` folder with `README.txt`, which describes the files and columns, `metadata.csv`, which lists the generation parameters and measured properties of every table, and the folders `ERR/`, `UNIQ/` and `SKEW/`. The `file` column of `metadata.csv` gives the path of each table inside `synthetic_data/`.

## Expected results

- `B_VIOLATION_Sensitivity_RWD.ipynb`, check against the authors' implementation: the largest difference per measure is below 10⁻¹⁵.
- `B_VIOLATION_Sensitivity_RWD.ipynb`, PR-AUC on the full RWD: ρ 41.1 %, g2 49.7 %, g3 66.9 % and g′3 90.1 %. The paper's Fig. 2a computes every value on the smaller RWD− subset, which we cannot rerun: its benchmark values are 41.7 %, 50.4 %, 67.4 % and 90.1 %, and relation by relation, 36 of our 40 values equal it at one decimal; the other four (ρ and g2 on R2 and R3) are lower.
- `B_Report_Checks.ipynb`, section 2: the gaps between our data and the released data are of the same order as the gaps between seeds 42 and 43. Mean table size is the exception, because the table size is drawn only 50 times per benchmark.
- `B_Report_Checks.ipynb`, section 3: our g2 gives a PR-AUC of 50.61 % on R2. With the authors' values for the tied candidates, the result depends on the library versions: 50.71 % with Python 3.9 and pandas 1.5.2, and 50.75 % with Python 3.12 and pandas 3.1.

## Results

`result/` holds the five exported figures, each as PNG and as SVG with the same name:

| Figure | Notebook | Content |
| --- | --- | --- |
| `fig_synthetic_overview.png` | `B_SyntheticData_VIOLATION.ipynb` | mean of the controlled property per step, for ERR, UNIQ and SKEW |
| `fig_separation.png` | `B_VIOLATION_Sensitivity_RWD.ipynb` | separation of the four measures (paper Fig. 1, VIOLATION column) |
| `fig_averages.png` | `B_VIOLATION_Sensitivity_RWD.ipynb` | mean measure values on B+ and B− |
| `fig_pr_curves.png` | `B_VIOLATION_Sensitivity_RWD.ipynb` | precision-recall curves on RWD |
| `fig_separation_released.png` | `B_Report_Checks.ipynb` | separation on the authors' released benchmark |

`result/tables/` holds the CSV files of `part_b_results.zip` and `part_b_checks.zip`, except the three large `scores_*.csv` files of the checks.

## Reproducibility

- With seed 42, `B_SyntheticData_VIOLATION.ipynb` reproduces all 15,000 CSV files and `metadata.csv` byte for byte in our environment. The ZIP file can differ between runs, because it stores file times.
- On R2, the PR-AUC of g2 depends on how a floating-point tie is broken, which differs between our code and the authors' code; section 3 of `B_Report_Checks.ipynb` shows how it changes with the library versions.

## Data and licences

- The 10 RWD relations and `ground_truth.csv` come from the paper repository at commit 890ea16; the notebooks download them at run time. Notebook 2 scores all 10 relations (1,634 non-exact candidates), the candidate set the group agreed on for Part B. Its results for R2 (`claims.csv`) and R3 (`dblp10k.csv`), the two relations prepared in `A_Data Preparation`, are in the R2 and R3 columns of `result/tables/rwd_pr_auc.csv`.

## Reference

M. Parciak, S. Weytjens, N. Hens, F. Neven, L. M. Peeters and S. Vansummeren. Measuring Approximate Functional Dependencies: A Comparative Study. ICDE 2024, pp. 3505–3518. doi:10.1109/ICDE60146.2024.00270.
