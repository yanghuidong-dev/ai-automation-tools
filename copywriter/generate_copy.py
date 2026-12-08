#!/usr/bin/env python3
"""文案批量生成：读 products.csv，逐件调用 OpenAI API（via a local OpenAI CLI helper）
生成小红书风格种草笔记，汇总写入 copy_output.md。
模型选择：先查 models 列表，优先最新旗舰 gpt-6.2-sol，被拒/超时逐级降 gpt-6.1-sol -> gpt-6-sol -> gpt-5.5。
"""
import csv
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
PRODUCTS = os.path.join(BASE, "products.csv")
OUT = os.path.join(BASE, "copy_output.md")
CLI = os.environ.get("OPENAI_CLI", "openai_cli.py")  # path to a local OpenAI CLI helper
MODELS = ["gpt-6.2-sol", "gpt-6.1-sol", "gpt-6-sol", "gpt-5.5"]

PROMPT = """你是一位小红书爆款文案写手。请为下面这件商品写一篇小红书种草笔记。

商品名称：{name}
类目：{cat}
核心卖点：{points}
价格：{price} 元

要求：
1. 第一行是标题，带 1-2 个 emoji，有钩子，不超过 20 字
2. 正文 150-220 字，第一人称真实分享口吻，分 3-4 段，可用少量 emoji 分隔，不要广告腔，不要出现"最好/第一/顶级"等违禁词
3. 最后一行是 5-6 个话题标签（#开头）
4. 只输出笔记本身，不要任何解释"""


def call_model(model: str, prompt: str) -> str:
    r = subprocess.run(
        ["python3", CLI, "chat", "--model", model, "--prompt", prompt],
        capture_output=True, text=True, timeout=300,
    )
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout)[:300])
    return r.stdout.strip()


def main():
    with open(PRODUCTS, encoding="utf-8") as f:
        products = list(csv.DictReader(f))
    print(f"共 {len(products)} 件商品，开始生成…")

    used_model = None
    sections = ["# 小红书种草笔记批量生成 · 样品输出\n"]
    for p in products:
        prompt = PROMPT.format(name=p["名称"], cat=p["类目"],
                               points=p["卖点"], price=p["价格"])
        text, err = None, None
        for model in ([used_model] if used_model else MODELS):
            try:
                text = call_model(model, prompt)
                used_model = model
                break
            except Exception as e:  # noqa: BLE001
                err = f"{model}: {e}"
                print(f"  模型 {model} 失败，尝试下一级…", file=sys.stderr)
        if text is None:
            print(f"生成失败，停手。最后错误：{err}", file=sys.stderr)
            sys.exit(1)
        print(f"  ✓ {p['名称']}（模型 {used_model}）")
        sections.append(f"## {p['名称']}（{p['类目']} · ¥{p['价格']}）\n\n{text}\n")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(sections))
    print(f"已生成 {OUT}，使用模型：{used_model}")


if __name__ == "__main__":
    main()
