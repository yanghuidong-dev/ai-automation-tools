#!/usr/bin/env python3
"""电商价格监控演示品
读 watchlist.csv -> 生成 7 天模拟价格历史 -> 输出 Excel 日报 + 文字摘要。
演示环境用种子随机生成模拟价格；真实交付时把 simulate_history() 换成目标平台采集逻辑即可。
"""
import hashlib
import os
import random
from datetime import date, timedelta

import pandas as pd
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.abspath(__file__))
WATCHLIST = os.path.join(BASE, "watchlist.csv")
HISTORY = os.path.join(BASE, "price_history.csv")
REPORT = os.path.join(BASE, "report.xlsx")
SUMMARY = os.path.join(BASE, "summary.txt")
DAYS = 7


def seed_for(name):
    return int(hashlib.md5(name.encode("utf-8")).hexdigest()[:8], 16)


def simulate_history(item, days=DAYS):
    rng = random.Random(seed_for(item["name"]))
    target = float(item["target"])
    price = target * rng.uniform(1.0, 1.18)
    drift = rng.uniform(-0.04, 0.015)  # 每件商品有自己的周趋势
    today = date.today()
    rows = []
    for i in range(days):
        change = drift + rng.uniform(-0.015, 0.015)
        if rng.random() < 0.12:
            change -= rng.uniform(0.05, 0.12)
        price = max(price * (1 + change), target * 0.8)
        rows.append({
            "date": (today - timedelta(days=days - 1 - i)).isoformat(),
            "name": item["name"],
            "price": round(price, 2),
        })
    return rows


def main():
    watch = pd.read_csv(WATCHLIST)
    watch.columns = ["name", "url", "target"]
    all_rows = []
    for _, item in watch.iterrows():
        all_rows.extend(simulate_history(item.to_dict()))
    hist = pd.DataFrame(all_rows)
    hist.to_csv(HISTORY, index=False, encoding="utf-8-sig")

    report_rows = []
    for _, item in watch.iterrows():
        name = item["name"]
        series = hist[hist["name"] == name].sort_values("date")
        cur = float(series.iloc[-1]["price"])
        prev = float(series.iloc[-2]["price"]) if len(series) > 1 else cur
        diff = round(cur - prev, 2)
        pct = round(diff / prev * 100, 2) if prev else 0.0
        target = float(item["target"])
        report_rows.append({
            "商品名": name,
            "链接": item["url"],
            "现价": cur,
            "昨日价": prev,
            "涨跌额": diff,
            "涨跌幅%": pct,
            "目标价": target,
            "低于目标价": "是" if cur < target else "否",
            "距目标价": round(cur - target, 2),
        })
    df = pd.DataFrame(report_rows)

    with pd.ExcelWriter(REPORT, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="价格日报")
        ws = writer.sheets["价格日报"]
        fill = PatternFill("solid", fgColor="FFC7CE")
        font = Font(color="9C0006", bold=True)
        hit_col = list(df.columns).index("低于目标价") + 1
        for r in range(2, len(df) + 2):
            if ws.cell(row=r, column=hit_col).value == "是":
                for c in range(1, len(df.columns) + 1):
                    ws.cell(row=r, column=c).fill = fill
                    ws.cell(row=r, column=c).font = font
        for i in range(1, len(df.columns) + 1):
            ws.column_dimensions[get_column_letter(i)].width = 24

    lines = ["价格监控日报 · " + date.today().isoformat(),
             "共监控 %d 件商品" % len(df), ""]
    hits = df[df["低于目标价"] == "是"]
    if len(hits):
        lines.append("【已跌破目标价 %d 件，可以下手】" % len(hits))
        for _, r in hits.iterrows():
            lines.append("- %s：现价 %s 元，目标价 %s 元（便宜 %s 元）" % (
                r["商品名"], r["现价"], r["目标价"], abs(r["距目标价"])))
        lines.append("")
    down = df[df["涨跌额"] < 0].sort_values("涨跌额")
    up = df[df["涨跌额"] > 0].sort_values("涨跌额", ascending=False)
    if len(down):
        lines.append("【今日降价】")
        for _, r in down.iterrows():
            lines.append("- %s：%s → %s 元（%s，%s%%）" % (
                r["商品名"], r["昨日价"], r["现价"], r["涨跌额"], r["涨跌幅%"]))
        lines.append("")
    if len(up):
        lines.append("【今日涨价】")
        for _, r in up.iterrows():
            lines.append("- %s：%s → %s 元（+%s，+%s%%）" % (
                r["商品名"], r["昨日价"], r["现价"], r["涨跌额"], r["涨跌幅%"]))
        lines.append("")
    text = "\n".join(lines) + "\n"
    with open(SUMMARY, "w", encoding="utf-8") as f:
        f.write(text)

    print("已生成 price_history.csv（%d 条价格记录）" % len(hist))
    print("已生成 report.xlsx / summary.txt")
    print(text)


if __name__ == "__main__":
    main()
