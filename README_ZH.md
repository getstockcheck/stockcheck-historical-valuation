[English](README.md) | **简体中文**

# 美股与港股 20 年历史估值分位开源数据集（StockCheck 示例库）

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25740349.svg)](https://doi.org/10.5281/zenodo.25740349)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](requirements.txt)
[![Dataset: 83,493 Rows](https://img.shields.io/badge/数据量-83%2C493_周频行-16A34A)](sample_data/valuation_percentile_sample_20y.csv)
[![Coverage: 100 US & HK Stocks](https://img.shields.io/badge/覆盖范围-50美股_%2B_50港股-0F172A)](sample_data/README.md)
[![PyPI](https://img.shields.io/badge/PyPI-stockcheck--valuation-3775A9?logo=pypi&logoColor=white)](https://pypi.org/project/stockcheck-valuation/)
[![Hugging Face](https://img.shields.io/badge/Hugging_Face-Dataset-FFD21E?logo=huggingface&logoColor=000)](https://huggingface.co/datasets/stockcheck/stock-valuation-quantile-cn-hk-us)
[![Kaggle](https://img.shields.io/badge/Kaggle-Dataset-20BEFF?logo=kaggle&logoColor=white)](https://www.kaggle.com/datasets/getstockcheck/stock-valuation-quantile-cn-hk-us)

开箱即用的 **20 年周频历史估值开源样本**，覆盖市值最大的 **50 只美股 + 50 只港股**（共 `83,493` 行，`2006-09-08` 至 `2026-09-04`），包含 `PE` / `PB` / `PS` 与**无未来函数（因果滚动窗口）**历史分位数，并附带零数据库依赖的筛选、双面板分位带绘图与均值回归研究脚本。

> 📊 获取全市场持续更新数据（**A 股 / 港股 / 美股约 14,600 只标的**、`3Y / 5Y / 10Y / 20Y` × 全市场/行业双重分位、财务红灯排雷与 128 个指数温度计）：**[股查查 getstockcheck.com](https://www.getstockcheck.com/)** · [English Version](https://www.getstockcheck.com/en/)

![腾讯 0700.HK 与苹果 AAPL.O 20 年 PE 历史估值分位带](assets/valuation_bands_preview.png)

---

## 30 秒零配置上手

无需数据库、无需 API Key、无需注册，3 行 Python 直接读取 CSV 筛选历史估值低位标的：

```python
import pandas as pd

url = "https://raw.githubusercontent.com/getstockcheck/stockcheck-historical-valuation/main/sample_data/valuation_percentile_sample_20y.csv"
df = pd.read_csv(url, parse_dates=["calc_date"])
latest = df.sort_values("calc_date").groupby("code").tail(1)
print(latest[latest["pe_pct_20y"] <= 20].sort_values("pe_pct_20y")[["market", "code", "name", "pe", "pe_pct_20y"]].head(10))
```

---

## 样本快照亮点（`2026-09-04`）

以下结果由 `examples/screen_historical_lows.py` 直接从 `sample_data/valuation_percentile_sample_20y.csv` 计算生成：

**最新 PE 20 年历史分位最低（≤20%）前 6 只**

| 市场 | 代码 | 公司简称 | PE | PE 20Y 分位 | PB | PB 20Y 分位 |
|---|---|---|---:|---:|---:|---:|
| HK | `2628.HK` | CHINA LIFE | 3.09 | **0.3%** | 1.53 | 10.2% |
| US | `AMZN.O` | Amazon.com | 20.60 | **0.6%** | 5.10 | 0.3% |
| US | `GOOG.O` | Alphabet C | 16.80 | **0.8%** | 6.40 | 73.5% |
| US | `GOOGL.O` | Alphabet A | 17.00 | **1.0%** | 6.50 | 76.3% |
| HK | `2318.HK` | PING AN | 5.67 | **1.1%** | 0.96 | 13.3% |
| HK | `1276.HK` | HENGRUI PHARMA | 34.80 | **1.5%** | 4.72 | 1.5% |

**最新 PE 20 年历史分位最高（≥80%）前 6 只**

| 市场 | 代码 | 公司简称 | PE | PE 20Y 分位 | PB | PB 20Y 分位 |
|---|---|---|---:|---:|---:|---:|
| HK | `0992.HK` | LENOVO GROUP | 64.00 | **99.4%** | 7.10 | 99.8% |
| HK | `0300.HK` | MIDEA GROUP | 15.10 | **97.1%** | 3.14 | 99.0% |
| US | `ASML.O` | ASML Holding | 54.00 | **96.3%** | 26.50 | 94.7% |
| US | `DELL.N` | Dell Technologies | 29.90 | **96.0%** | -238.59 | NaN |
| US | `CSCO.O` | Cisco Systems | 32.50 | **95.9%** | 8.60 | 98.6% |
| US | `MRK.N` | Merck | 117.00 | **95.7%** | 8.80 | 97.4% |

---

## 因果分位均值回归检验（未来 52 周估值倍数变化）

运行 `python examples/percentile_mean_reversion_study.py --metric pe --horizon-weeks 52`（严格无未来函数，按当周因果滚动分位分 5 组）：

| `pe_pct_20y` 分位组 | 样本周数 | 覆盖标的数 | 未来 52W PE 中位变化 | 中位分位漂移 | 估值扩张占比 |
|---|---:|---:|---:|---:|---:|
| `0–20%` | 19,473 | 90 | **+10.6%** | +12.1 pt | 62.0% |
| `20–40%` | 11,951 | 90 | **+3.9%** | +7.2 pt | 54.0% |
| `40–60%` | 10,686 | 90 | **+0.0%** | +0.0 pt | 49.9% |
| `60–80%` | 11,040 | 88 | **-5.1%** | -7.0 pt | 43.4% |
| `80–100%` | 14,193 | 83 | **-17.2%** | -14.6 pt | 32.0% |

*注：本检验衡量的是**估值倍数（Multiple）自身的均值回归**，而非股票价格总回报。*

---

## 可运行示例脚本

```bash
pip install pandas numpy matplotlib

# 1. 查看单只股票近 20 年周频估值走势
python scripts/read_stock_history.py 0700.HK

# 2. 筛选历史估值低位 / 高位标的
python examples/screen_historical_lows.py --market ALL --mode low --top 10
python examples/screen_historical_lows.py --market HK --metric pb --mode low --threshold 25

# 3. 绘制任意标的的双面板 20 年估值分位带图表
python examples/plot_valuation_band.py --codes 0700.HK AAPL.O --metric pe --out my_band.png

# 4. 运行因果分位均值回归统计检验
python examples/percentile_mean_reversion_study.py --metric pe --horizon-weeks 52

# 5. 运行全部单元测试
python -m unittest discover -s tests -v
```

### 从自有 Postgres 数据库重新导出

`scripts/export_valuation_sample.py` 仅从环境变量或 `.env`（已加入 `.gitignore`）读取数据库凭据，代码内绝不包含任何硬编码密码：

```bash
pip install -r requirements.txt
cp .env.example .env   # 填入 STOCKCHECK_DB_USER / STOCKCHECK_DB_PASSWORD
python scripts/export_valuation_sample.py --top-n 50 --years 20
```

---

## 方法论说明与合规声明

- **因果滚动窗口（无未来函数）**：每周分位数仅与该日期及之前的历史观测池比较。
- **简化示例说明**：本仓库示例仅演示单股自身历史分位；[股查查（getstockcheck.com）](https://www.getstockcheck.com/) 完整版额外包含全市场/行业相对分位、Altman Z-Score、Beneish M-Score、股东回报与指数温度计。
- **异常与新股处理**：负值倍数（如亏损期或负净资产）不计入分位样本池；上市不足约 1 年的新股分位输出为 `NaN`。
- **免责声明**：本仓库所有数据与脚本**仅供研究与学习使用，不构成任何投资建议**，不保证数据完全无缺口或无第三方源误差。

---

## 开源生态与相关指南

- PyPI 工具包：[`stockcheck-valuation`](https://pypi.org/project/stockcheck-valuation/)
- Hugging Face 数据集：[`stockcheck/stock-valuation-quantile-cn-hk-us`](https://huggingface.co/datasets/stockcheck/stock-valuation-quantile-cn-hk-us)
- Kaggle 数据集：[CN/HK/US Valuation Quantiles](https://www.kaggle.com/datasets/getstockcheck/stock-valuation-quantile-cn-hk-us) · [全球主要指数 20 年估值分位](https://www.kaggle.com/datasets/getstockcheck/global-index-valuation-percentiles-pepb-20y)
- 方法论与在线工具：[估值分位数说明](https://www.getstockcheck.com/en/guides/historical-valuation-percentile-explained/) · [主要指数估值温度计](https://www.getstockcheck.com/en/index_valuation.html) · [数据来源与方法论](https://www.getstockcheck.com/en/guides/stockcheck-methodology-data-sources/)

---

## 引用方式（Citation）

如在学术研究、课程教学或量化报告中使用本数据集或无未来函数分位脚本，请引用 CERN Zenodo 归档版本（`v1.0.0`）：

**APA**
> Weng, T. (2026). *StockCheck 20-Year Historical Valuation Percentiles Dataset (US & Hong Kong Top 100 Equities, 2006–2026)* (Version v1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25740349

**BibTeX**
```bibtex
@dataset{weng_2026_stockcheck_20y_valuation,
  author       = {Weng, Tianhang},
  title        = {{StockCheck 20-Year Historical Valuation Percentiles Dataset (US \& Hong Kong Top 100 Equities, 2006--2026)}},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {v1.0.0},
  doi          = {10.5281/zenodo.25740349},
  url          = {https://doi.org/10.5281/zenodo.25740349}
}
```

*Concept DOI（永久指向最新版本）：`10.5281/zenodo.25740348`。*

---

## License

仓库代码基于 [MIT License](LICENSE) 开源；示例数据衍生自公开市场数据源，仅作研究与教学演示用途。

如果这份开源数据或无未来函数分位脚本对你的量化 / 价值研究有帮助，欢迎点一颗 ⭐ 支持！
