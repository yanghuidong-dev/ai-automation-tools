#!/usr/bin/env python3
"""一键清洗 + 汇总：读 raw_sales_messy.xlsx（多 sheet、格式不一、含空行/重复行），
清洗后输出 summary_report.xlsx（按类目 / 按渠道 / 按月趋势 / Top10 商品 四个 sheet）。
"""
import os
import re

import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(BASE, "raw_sales_messy.xlsx")
OUT = os.path.join(BASE, "summary_report.xlsx")
CLEAN = os.path.join(BASE, "cleaned_sales.xlsx")

COLMAP = {"销量": "数量", "单价(元)": "单价"}


def parse_date(v, year=2026):
    if pd.isna(v):
        return pd.NaT
    s = str(v).strip()
    m = re.match(r"(\d+)月(\d+)日", s)
    if m:
        return pd.Timestamp(year=year, month=int(m.group(1)), day=int(m.group(2)))
    return pd.to_datetime(s, errors="coerce")


def main():
    sheets = pd.read_excel(RAW, sheet_name=None)
    frames = []
    for name, df in sheets.items():
        df = df.rename(columns=COLMAP)
        frames.append(df)
    raw = pd.concat(frames, ignore_index=True)
    raw_count = len(raw)

    df = raw.dropna(how="all")                                   # 去空行
    df = df.dropna(subset=["商品", "数量"])                       # 去关键字段缺失
    df["日期"] = df["日期"].apply(parse_date)                     # 统一日期
    df = df.dropna(subset=["日期"])
    df["单价"] = (df["单价"].astype(str).str.replace("¥", "", regex=False)
                  .str.strip())
    df["单价"] = pd.to_numeric(df["单价"], errors="coerce")
    df["数量"] = pd.to_numeric(df["数量"], errors="coerce").astype(int)
    df = df.drop_duplicates()                                     # 去重
    df["金额"] = (df["数量"] * df["单价"]).round(2)
    df["月份"] = df["日期"].dt.strftime("%Y-%m")
    df = df.sort_values("日期").reset_index(drop=True)
    clean_count = len(df)

    df.to_excel(CLEAN, index=False)

    by_cat = (df.groupby("类目")
                .agg(订单数=("商品", "count"), 总数量=("数量", "sum"),
                     总金额=("金额", "sum"))
                .reset_index().sort_values("总金额", ascending=False))
    by_ch = (df.groupby("渠道")
               .agg(订单数=("商品", "count"), 总数量=("数量", "sum"),
                    总金额=("金额", "sum"))
               .reset_index().sort_values("总金额", ascending=False))
    by_month = (df.groupby("月份")
                  .agg(订单数=("商品", "count"), 总数量=("数量", "sum"),
                       总金额=("金额", "sum"))
                  .reset_index())
    top10 = (df.groupby("商品")
               .agg(总数量=("数量", "sum"), 总金额=("金额", "sum"))
               .reset_index().sort_values("总金额", ascending=False).head(10))

    with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
        by_cat.to_excel(writer, index=False, sheet_name="按类目汇总")
        by_ch.to_excel(writer, index=False, sheet_name="按渠道汇总")
        by_month.to_excel(writer, index=False, sheet_name="按月趋势")
        top10.to_excel(writer, index=False, sheet_name="Top10商品")

    print(f"原始 {raw_count} 行 -> 清洗后 {clean_count} 行（去掉空行/缺失/重复 {raw_count - clean_count} 行）")
    print(f"总销售额 {df['金额'].sum():,.2f} 元")
    print(f"已生成 {CLEAN}")
    print(f"已生成 {OUT}（按类目汇总 / 按渠道汇总 / 按月趋势 / Top10商品）")


if __name__ == "__main__":
    main()
