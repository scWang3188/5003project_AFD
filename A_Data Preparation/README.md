# Track 2 · Member A · Real-world Data Preparation

本模块复现 Parciak et al. (2025) 第 7.1 节中的真实数据准备流程，选用作者 RWD 基准中的 **TSA Claims（R2）** 和 **DBLP（R3）**。两张表各包含 2 个带违反记录的设计依赖，以及其他供排名比较的候选。DBLP 还包含论文用于比较的示例 `p2booktitlefull → p2booktitle` 和 `p2title → p2type`。这里使用原始 RWD 子集（保留两张表上所有可评估的非精确候选）。如小组使用运行时间较长的度量，应在计算后对各度量采用相同的候选集合，并报告实际保留的候选与正例数。

## 运行

需要 Python 3.11 或更新版本，仅使用标准库。解压后在本目录运行：

```powershell
python prepare_rwd.py --output data/rebuilt
python -m unittest -v
```

包内已有 `data/prepared`。使用新的输出目录可保留现有结果。若仅上传或取得了脚本，联网时可从 Zenodo 补齐三个原始文件，然后生成默认的 `data/prepared`：

```powershell
python prepare_rwd.py --download
```

从作者的 Zenodo 页面手动下载的 `claims.csv`、`dblp10k.csv`、`ground_truth.csv` 都放在 `data/raw`。脚本根据页面公布的 MD5 校验原始文件。若只运行一张表，例如 Claims，使用 `--tables claims.csv`。

## 处理规则

1. 校验原始文件、表头和行列数；Claims 的 `Airport Code`、`Airport Name` 分别映射为标注使用的 `AirportCode`、`AirportName`。
2. 将仅含空白的单元格统一为空字段。其余值按照文本保留（包括前导零、大小写、标点及首尾空格），并保留行顺序和重复行；避免改变频数与真实违规。
3. 枚举所有有方向的不同列对 `lhs → rhs`。每个候选只使用两个字段均非空的记录。若同一 LHS 值对应多个 RHS 值，该候选存在违反。
4. 将作者的人工标注按 `table,lhs,rhs` 与候选匹配。具有完整记录且无违反的列对属于精确 FD。论文中的 0.5 门槛用于筛选人工审查对象；本脚本使用既有人工标注，并按论文的 AFD 发现定义保留所有存在违反的候选，避免按某个度量预筛评估名单。

## 输出与交接

| 文件 | 用途 |
| --- | --- |
| `data/prepared/clean/claims.csv` 和 `dblp10k.csv` | B、C、D 读取的评估关系表 |
| `data/prepared/candidate_fds.csv` | B、C、D 共用的候选名单和 PR-AUC 标签。只包含存在违反的候选 |
| `data/prepared/candidate_audit.csv` | 所有至少有一条完整记录的列对，包含精确 FD |
| `data/prepared/data_dictionary.csv` | 每列的原始列名、清洗后列名、英文含义、类型、缺失数和非缺失唯一值数 |
| `data/prepared/dataset_summary.csv` | 样本规模、候选筛选及正负例统计 |

每条候选由 `table,lhs,rhs` 唯一识别。`label=1` 表示作者确认具有业务含义且实际有违反的 AFD，`label=0` 表示其余评估候选。`is_design_fd` 表示是否在人工标注中。`n_complete_rows` 是该列对的有效记录数，`n_conflicting_lhs_values` 是映射到多个 RHS 值的不同 LHS 取值数。

下面的 pandas 片段演示如何取出一个候选的评分数据，其他候选适用同一做法。保存评分时保留 `table,lhs,rhs,label`，同时确保所有方法使用同一批候选及一致的分数方向。

```python
from pathlib import Path
import pandas as pd

root = Path("data/prepared")
candidate = pd.read_csv(root / "candidate_fds.csv").iloc[0]
relation = pd.read_csv(root / "clean" / candidate.table,
                       dtype=str, keep_default_na=False, na_values=[""])
pair = relation[[candidate.lhs, candidate.rhs]].dropna()
assert len(pair) == candidate.n_complete_rows
# 将 pair、candidate.lhs、candidate.rhs 传入小组实现的评分函数。
```

| 表 | 行数 | 列数 | 评估候选 | 正例 | 负例 | 人工标注的精确 FD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Claims | 97,231 | 13 | 142 | 2 | 140 | 2 |
| DBLP | 10,000 | 34 | 610 | 2 | 608 | 75 |
| 合计 | 107,231 | — | 752 | 4 | 748 | 77 |

## 来源

- Parciak et al. (2025), *Measuring approximate functional dependencies: a comparative study*. The VLDB Journal 34, 56. [论文 DOI](https://doi.org/10.1007/s00778-025-00931-x) · [作者的 GitHub](https://github.com/UHasselt-DSI-Data-Systems-Lab/paper-afd-comparative-study)
- Parciak et al. (2023), *Annotated Benchmark of Real-World Data for Approximate Functional Dependency Discovery*, v1.0.0，CC BY 4.0。包内 `data/raw` 采用该版本原始文件。`data/prepared` 包含上述转换及派生标签。原始表的出处为美国国土安全部 TSA Claims Data 及 HPI 的 DBLP Dataset 2。[基准数据 DOI](https://doi.org/10.5281/zenodo.8098909) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

