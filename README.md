# AI Automation Tools for Small Businesses

Three small, working automation tools I build for small merchants and ops teams. Each one runs end-to-end and ships with real sample input/output in its folder.

## What's inside

### 1. price-monitor — e-commerce price tracking
Watches a product list and produces a daily Excel price report: current vs. yesterday, change %, target price, with rows that hit the target highlighted in red, plus a plain-text summary ready to paste into chat. (Demo data is simulated and reproducible; the collection layer swaps in per platform.)

### 2. excel-report — messy spreadsheet cleanup & reporting
Takes a messy multi-sheet sales ledger (mixed date formats, inconsistent column names, blank/duplicate rows, currency symbols) and produces a cleaned detail file plus a summary workbook: by category, by channel, monthly trend, Top 10 products. Sample run: 247 raw rows → 220 clean rows, totals reconcile to ¥138,205.55.

### 3. copywriter — batch product copy generation
Reads a product table (name, category, selling points, price) and batch-generates Xiaohongshu-style product notes via the GPT API, with a model fallback chain and ad-law-safe wording constraints built into the prompts. Sample output for 5 products is included.

## Stack
Python 3, pandas/openpyxl, OpenAI API. Built and tested in December 2026.

---

三个面向小商家的自动化小工具，均可端到端运行，各目录内含真实示例输入与输出：电商价格监控日报、乱账 Excel 一键清洗出报表、商品文案批量生成。
