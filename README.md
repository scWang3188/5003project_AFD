# Approximate Functional Dependency Experiments

This project reproduces experiments from Parciak et al., *Measuring Approximate Functional Dependencies: A Comparative Study*. It evaluates how VIOLATION, SHANNON, and LOGICAL measures score approximate functional dependencies (AFDs) on synthetic benchmarks and how well they rank annotated dependencies in real-world data. [Paper](https://doi.org/10.1007/s00778-025-00931-x)

## Repository structure

| Path | Contents |
| --- | --- |
| [A_Data Preparation](A_Data%20Preparation/) | Standard-library preprocessing scripts in `code/`, source CSVs in `raw/`, and clean tables, labeled candidates, and audit files in `result/` |
| [B_VIOLATION_Measure](B_VIOLATION_Measure/) | Colab notebooks that generate the ERR, UNIQ, and SKEW benchmarks, evaluate VIOLATION measures, and check reproduction results. Figures and CSVs are in `result/`. |
| [C_SHANNON Measure](C_SHANNON%20Measure/) | Shannon scoring functions in `shannon.py`, the experiment runner in `run_experiments.py`, and reports, scores, and plots in the module folder and `results/` |
| [D_LOGICAL_Measure](D_LOGICAL_Measure/) | LOGICAL measure validation, synthetic sensitivity, and real-world precision–recall notebooks in `code/`, with exported figures and a workbook in `results/` |
| `C_SHANNON_Replication.pptx` and `D_LOGICAL_Replication.pptx` | Replication presentations |

## Setup

Use Python 3.11 or later for a shared local environment. Run the PowerShell commands below from the repository root unless indicated otherwise.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r "C_SHANNON Measure/requirements.txt" notebook
```

A uses only the Python standard library. The requirements file installs NumPy, pandas, SciPy, matplotlib, and scikit-learn for the local experiments. Jupyter Notebook opens the D notebooks. B is designed for Google Colab, which provides NumPy, pandas, matplotlib, scikit-learn, and tqdm. B's real-world evaluation and optional checks need internet and Git to fetch upstream data and code.

## Run the experiments

### A. Prepare the real-world data

The checked-in output under `A_Data Preparation/result/` can be used immediately. To rebuild it into a separate directory, run:

```powershell
python "A_Data Preparation/code/prepare_rwd.py" --raw-dir "A_Data Preparation/raw" --output "A_Data Preparation/rebuilt"
```

The output directory contains `candidate_fds.csv` and `clean/`, which C and D use. It also contains the candidate audit, dataset summary, and data dictionary. The two tables, TSA Claims and DBLP, contribute 752 non-exact candidates, including four labeled positives. The original CSVs come from the authors' benchmark. [Real-world benchmark](https://doi.org/10.5281/zenodo.8098909)

### B. Generate synthetic data and evaluate VIOLATION measures

Open the notebooks in `B_VIOLATION_Measure/code/` in Google Colab and choose **Runtime → Run all** for each one.

1. Run `B_SyntheticData_VIOLATION.ipynb` and download `synthetic_data.zip`. It contains 15,000 tables generated with seed 42. Extract it at the repository root. The resulting `synthetic_data/` directory contains `metadata.csv` and the `ERR/`, `UNIQ/`, and `SKEW/` subdirectories.
2. Run `B_VIOLATION_Sensitivity_RWD.ipynb` and upload the original ZIP when prompted. Download `part_b_results.zip` for synthetic sensitivity, real-world scores, and PR-AUC. This notebook fetches all ten real-world relations from the paper repository at commit `890ea16`.
3. Optionally run `B_Report_Checks.ipynb`. Upload the two preceding notebooks when prompted. It exports `part_b_checks.zip` with benchmark comparison and tie-handling checks.

Use the same extracted synthetic benchmark for C and D. For real-world comparisons across measures, use the same candidate set. B's full RWD results cover ten relations, while C and D use the TSA Claims and DBLP subset prepared by A. [B notebook details](B_VIOLATION_Measure/README.md)

### C. Evaluate SHANNON measures

```powershell
python "C_SHANNON Measure/run_experiments.py" --real-dir "A_Data Preparation/result" --output "C_SHANNON Measure/rebuilt"
```

The runner looks for `synthetic_data/` at the repository root. Add `--only real` to run before generating synthetic data, or `--only synthetic` to run only the synthetic experiment. For regenerated real-world inputs, pass `--real-dir "A_Data Preparation/rebuilt"`. The output includes scores, sensitivity summaries and plots, and real-world precision–recall curves and PR-AUC. [C measure and output details](C_SHANNON%20Measure/README.md)

### D. Evaluate LOGICAL measures

Launch Jupyter with `python -m notebook`, then open the notebooks in `D_LOGICAL_Measure/code/`. Run each notebook's cells in order. Use the input paths below, which assume the notebook kernel starts in `D_LOGICAL_Measure/code/`.

| Notebook | Input setup | Output |
| --- | --- | --- |
| `sensitivity_logical.ipynb` | In both synthetic data reads, replace `"synthetic_data"` with `os.path.join("..", "..", "synthetic_data")`. Move any old `synthetic_scores.csv` out of the notebook directory to recompute scores. | Binned sensitivity analysis, `synthetic_scores.csv`, and `sensitivity.png` |
| `pr_auc_logical.ipynb` | Set `DATA = os.path.join(os.getcwd(), "..", "..", "A_Data Preparation", "result")`. Use `"rebuilt"` in place of `"result"` if you regenerated the inputs. | Real-world PR-AUC and ranking analysis, and `pr_curves.png` |
| `measures_logical.ipynb` | For the implementation cross-check, make the authors' `afd_measures.measures` and `synthetic_data.generator` modules importable. The notebook adds a local `lib/` directory to its import path. | Comparisons against the authors' implementation |

The two experiment notebooks include their own scoring functions and can run independently of the cross-check notebook. Figures saved with relative filenames appear in the kernel's working directory. [Authors' code](https://github.com/UHasselt-DSI-Data-Systems-Lab/paper-afd-comparative-study)
