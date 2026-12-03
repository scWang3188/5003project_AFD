# C · Shannon AFD measures

[English README](README.en.md)

本模块复现 Parciak 等人[论文正文](https://arxiv.org/html/2312.06296)第 IV-C、IV-E 节的 Shannon 指标，以及第 V、VI 节对应的实验。真实数据使用组内已准备好的 TSA Claims 和 DBLP 两个原论文基准子集。

## 运行

使用 Python 3.10 或更新版本。在项目根目录执行：

```powershell
python -m pip install -r "C_SHANNON Measure/requirements.txt"
python "C_SHANNON Measure/run_experiments.py"
```

可用 `--only synthetic` 或 `--only real` 单独运行一组实验。默认从相邻的 `synthetic_data` 和 `A_Data Preparation` 读取输入，结果保存到本模块的 `results`。用 `--output` 可指定另一个目录。

## 评分实现

令 `C = H(Y|X)`，`M = H(Y)`，`E = Eπ[H(Yπ|X)]`，熵统一以 bit 为单位。

| 指标 | 公式 |
| --- | --- |
| g₁ˢ | max(1 − C, 0) |
| FI | 1 − C/M |
| RFI+ | max(E − C, 0)/M |
| RFI′+ | max(E − C, 0)/E |
| SFI | 给所有观测取值组合的联合频数加 α 后计算 FI |

RFI 的置换期望通过固定边际下每个联合频数的超几何分布求和，相同边际频数合并计算。SFI 对未观测组合的熵贡献用其数量一次性计入。实验采用加一平滑（α=1），可用 `--alpha` 调整。两列按候选关系逐对排除缺失行。左列唯一或右列常量时，各指标按论文的实验约定记为 1。

## 结果文件

| 文件 | 内容 |
| --- | --- |
| `synthetic_scores.csv` | 15,000 张合成表的元数据和五项评分 |
| `sensitivity.csv`、`sensitivity.png` | ERR、UNIQ、SKEW 的分箱统计和曲线。分离度为同箱正例均分减负例均分。缺一类样本的箱保留计数，分离度留空 |
| `real_scores.csv` | 752 个真实候选列对的标签及五项评分，可供其他组员合并对比 |
| `pr_auc.csv` | 分表和合并的梯形 PR-AUC、Average Precision 与正例比例 |
| `precision_recall.csv`、`precision_recall.png` | PR 曲线坐标及对应图 |

## 合成数据结果

| 指标 | ERR | UNIQ | SKEW |
| --- | ---: | ---: | ---: |
| g₁ˢ | 0.843 | 0.724 | 0.529 |
| FI | 0.201 | 0.158 | 0.295 |
| RFI+ | 0.207 | 0.163 | 0.302 |
| RFI′+ | 0.907 | 0.948 | 0.964 |
| SFI | 0.002 | 0.004 | 0.007 |

上表为同时有正负样本的各箱分离度的等权平均。RFI′+ 在三组实验中的平均分离度均最高。ERR 中，RFI′+ 从最低错误率箱的 0.995 降到最高错误率箱的 0.819。UNIQ 中，它在最接近唯一的箱降到 0.839。SFI 在当前数据和 α=1 的设置下，各组的平均分离度都接近零。

UNIQ 的首箱没有样本。SKEW 中有 42 张表的偏度大于 10，这些表保留在逐表评分中，分箱曲线使用说明文件指定的 [0, 10] 范围。

## 真实数据结果

| 指标 | TSA Claims | DBLP | 合并 |
| --- | ---: | ---: | ---: |
| g₁ˢ | 1.0000 | 0.0567 | 0.3424 |
| FI | 1.0000 | 0.0487 | 0.0991 |
| RFI+ | 1.0000 | 0.1815 | 0.6710 |
| RFI′+ | 1.0000 | 1.0000 | 0.9438 |
| SFI | 1.0000 | 0.0035 | 0.5038 |

在这两个子集上，RFI′+ 的合并 PR-AUC 最高，与论文正文中 Shannon 类的整体结果方向一致。两表各有两个正例，合并 PR-AUC 为按 752 个候选重新排序计算的结果，受跨表分数排序影响。论文正文报告的 RWD− 总体结果覆盖更多表和不同的候选集合。
