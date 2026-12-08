#!/usr/bin/env python3
"""生成「乱账」示例数据：3 个月销售流水，3 个 sheet 格式各异，
含空行、重复行、日期格式不统一（2026/1/5、2026-01-05、1月5日混排）、金额带货币符号等真实脏数据特征。
"""
import os
import random

import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "raw_sales_messy.xlsx")

PRODUCTS = [
    ("琥珀香薰蜡烛", "家居香氛", 89),
    ("大豆蜡替换芯", "家居香氛", 39),
    ("藤条扩香 200ml", "家居香氛", 119),
    ("陶瓷茶杯套装", "餐厨器具", 159),
    ("铸铁珐琅锅 24cm", "餐厨器具", 429),
    ("竹纤维四件套", "家纺布艺", 299),
    ("纯棉浴巾 2条装", "家纺布艺", 79),
    ("亚麻抱枕套", "家纺布艺", 59),
    ("桌面加湿器", "小家电", 139),
    ("LED 化妆镜", "小家电", 199),
    ("便携榨汁杯", "小家电", 99),
    ("真皮卡包", "箱包配件", 169),
    ("帆布托特包", "箱包配件", 129),
    ("羊毛围巾", "服饰配件", 189),
    ("遮阳渔夫帽", "服饰配件", 69),
]
CHANNELS = ["淘宝", "拼多多", "抖音小店", "微信小店", "线下门店"]

rng = random.Random(2026)


def make_rows(month: int, n: int):
    rows = []
    for _ in range(n):
        name, cat, price = rng.choice(PRODUCTS)
        qty = rng.randint(1, 8)
        day = rng.randint(1, 28)
        # 三种日期写法随机混
        style = rng.random()
        if style < 0.4:
            d = f"2026-{month:02d}-{day:02d}"
        elif style < 0.7:
            d = f"2026/{month}/{day}"
        else:
            d = f"{month}月{day}日"
        p = price * rng.choice([1, 1, 0.9, 0.85])
        # 单价有时带 ¥ 符号
        p_str = f"¥{p:.0f}" if rng.random() < 0.25 else round(p, 2)
        rows.append({
            "日期": d, "商品": name, "类目": cat,
            "渠道": rng.choice(CHANNELS), "数量": qty, "单价": p_str,
        })
    return rows


def main():
    with pd.ExcelWriter(OUT, engine="openpyxl") as writer:
        total = 0
        for month, sheet, n in [(1, "1月销售", 75), (2, "2月流水", 70), (3, "三月", 75)]:
            rows = make_rows(month, n)
            # 塞重复行和空行
            rows += [dict(r) for r in rng.sample(rows, 6)]
            df = pd.DataFrame(rows)
            df = pd.concat([df.iloc[:10], pd.DataFrame([{}] * 3), df.iloc[10:]],
                           ignore_index=True)
            if month == 2:  # 第二个月把列名也写得不一样
                df = df.rename(columns={"单价": "单价(元)", "数量": "销量"})
            df.to_excel(writer, index=False, sheet_name=sheet)
            total += len(rows)
    print(f"已生成 {OUT}，约 {total} 行数据（另含空行）")


if __name__ == "__main__":
    main()
