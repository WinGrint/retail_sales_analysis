# 零售销售数据分析

基于 **模拟数据** 的 2024 年零售销售分析项目，覆盖从数据生成、清洗、指标计算到业务洞察与 Power BI 可视化的完整流程。

> ⚠️ 数据为 `scripts/generate_data.py` 生成的模拟数据（约 1 万行），仅用于分析流程演示与业务方法学习，不含任何真实客户信息。

## 技术栈

Python · SQLite / MySQL 8.0+ · Power BI · CSV / Excel

## 目录结构

```
├── scripts/
│   ├── generate_data.py   # 生成模拟零售订单数据（含刻意埋入的数据质量问题）
│   └── run_analysis.py    # 执行 sql/ 下脚本并导出结果到 output/
├── sql/
│   ├── 01_create_tables.sql    # 建表
│   ├── 02_data_cleaning.sql    # 去重、过滤缺失/异常、清洗汇总
│   ├── 03_kpi_metrics.sql      # 整体/月度/品类/地区/渠道/Top10 指标
│   └── 04_insights.sql         # 折扣-利润、亏损品类、退货率等业务洞察
├── data/
│   ├── retail_orders_raw.csv   # 原始数据（含问题数据）
│   └── retail.db               # SQLite 分析数据库
├── output/                     # 各 SQL 查询导出的结果 CSV
├── report/
│   └── analysis_report.md      # 最终分析报告
├── assets/                     # Power BI 图表截图
├── 零售销售数据分析.pbix       # Power BI 报表
└── 操作步骤.md                 # 完整操作步骤手册
```

## 快速开始

### 1. 生成模拟数据

```bash
python scripts/generate_data.py
```

输出 `data/retail_orders_raw.csv`（约 1 万行，含 40 条重复、25 条缺失单价、15 条缺失地区、20 条折扣异常、5 条数量为负）。

### 2. 运行分析

```bash
python scripts/run_analysis.py
```

依次执行 `sql/` 下脚本，生成 `data/retail.db` 与 `output/*.csv`。

### 3. 打开 Power BI 报表

用 Power BI Desktop 打开 `零售销售数据分析.pbix`，或参照 [操作步骤.md](./操作步骤.md) 从零搭建可视化。

## 核心结论摘要

- 家具家居品类折扣过深（24%~32%），沙发/桌椅/灯具全年亏损，是主要利润拖累；
- 东北、西南退货率（5.76% / 5.40%）显著高于其他地区，重点集中在服饰鞋包；
- 11 月（双 11）销售额占全年 13.5%，大促效应明显；9 月利润率全年最低。

详细分析见 [report/analysis_report.md](./report/analysis_report.md)。

## 许可

本项目仅用于学习演示，数据均为模拟生成。
