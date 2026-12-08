# 演示品 2：Excel 报表自动化（excel-report）

## 解决什么问题
小商家/运营每月对账：几个月的流水散在多个 sheet 里，日期写法不一、列名不一、还有空行和重复行，人工整理大半天。这个工具一条命令清洗干净并直接出汇总报表。

## 怎么运行
```bash
pip install -r requirements.txt
python3 make_messy_data.py    # ① 先生成示例「乱账」（已有真实乱账可跳过，把文件命名为 raw_sales_messy.xlsx 即可）
python3 clean_and_report.py   # ② 一键清洗 + 出报表
```

## 输入 / 输出
- 输入：`raw_sales_messy.xlsx`——3 个 sheet（1月销售/2月流水/三月），共 247 行，含空行、重复行、三种日期格式混排（2026-01-05 / 2026/1/5 / 1月5日）、单价带 ¥ 符号、第二个月列名不同（销量、单价(元)）
- 输出：
  - `cleaned_sales.xlsx`：清洗后的明细 220 行（去掉 27 行空行/缺失/重复，日期统一、金额列算好）
  - `summary_report.xlsx`：4 个 sheet——按类目汇总 / 按渠道汇总 / 按月趋势 / Top10商品
- 本次运行总销售额：138,205.55 元

