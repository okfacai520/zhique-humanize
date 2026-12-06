#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""one_check.py — 一条命令跑完所有闸（v8.0，2026-12-04）

    python3 scripts/one_check.py 稿件.txt

输出三段：硬指标 / 红线（有一条就不许投）/ 黄线（可投但预期打折）+ 预期档位区间。
判据全部来自实测，不来自手感：

  红线 1 论断句（v3 实证：两句 40 字，52.92%→0%）
  红线 2 零容忍词
  红线 3 字数不在 850–1250
  红线 4 句均不在 21–32、段均不在 36–56
  红线 5 含数字段 <75%（61%→0 分，71%→44 分，76–87%→100 分）
  黄线 1 无“我”的客观说明段 ≥4（工具介绍必白）
  黄线 2 相邻两段都无“我”（并列清单）
  黄线 3 工具主语句 >6 段
"""
import re
import subprocess
import sys
import os

BAN = ["我才明白", "才明白", "从此", "从那天起", "这说明", "也就说明", "也就是说",
       "关键不在于", "关键在于", "说到底", "归根到底", "不是工具", "本质上是"]
BAN_RE = [r"不是[^。！？]{2,18}，?而是", r"(这|那)说明", r"真正.{0,4}(区别|问题|原因)"]
PERSON = ["老周", "老王", "他", "她", "对方", "客户", "老板", "群友", "邻居", "朋友",
          "同事", "买家", "卖家", "群里", "我妈", "老婆", "师傅", "店主", "店长"]
TOOLSUBJ = re.compile(r"^(第[一二三四五]个|它|这个|这款|用第|想只|要按|文档里)")
ADVANCE = ["后来", "结果", "当天", "第二天", "第 3 天", "第 2 天", "于是", "回头", "那天",
           "然后", "隔天", "过两天", "上周", "第二天早上", "当晚", "这才"]


def main(path):
    t = open(path, encoding="utf-8").read()
    n = len(t)
    ps = [p.strip() for p in t.split("\n") if p.strip()]
    sents = [s for s in re.split(r"[。！？!?]", t) if s.strip()]
    seg_mean = sum(len(p) for p in ps) / len(ps)
    sent_mean = sum(len(s) for s in sents) / len(sents)
    num_ratio = sum(1 for p in ps if re.search(r"\d", p)) / len(ps)
    toolseg = sum(1 for p in ps if TOOLSUBJ.match(p))

    print("=" * 54)
    print(f"稿件：{os.path.basename(path)}")
    print(f"字数 {n}｜段 {len(ps)}｜段均 {seg_mean:.0f}｜句均 {sent_mean:.1f}｜含数字段 {num_ratio:.0%}")
    print("=" * 54)

    red, yellow = [], []

    # 红线：论断句
    hits = []
    for w in BAN:
        if w in t:
            hits.append(w)
    for r in BAN_RE:
        for m in re.finditer(r, t):
            hits.append(m.group(0)[:12])
    if hits:
        red.append(f"论断句 {len(hits)} 处：{'、'.join(hits[:6])}（v3 实证：两句就能 52.92%→0%）")

    # 红线：字数与节奏
    if not (850 <= n <= 1250):
        red.append(f"字数 {n} 不在 850–1250")
    if not (21 <= sent_mean <= 32):
        red.append(f"句均 {sent_mean:.1f} 不在 21–32（<21 太碎，>32 太黏）")
    seg_ok = 36 <= seg_mean <= 56

    # 数字颗粒：<65% 是红线；65–74% 是黄线（实测 71%→44、72%→78，有波动）
    miss = [i + 1 for i, p in enumerate(ps) if not re.search(r"\d", p)]
    if num_ratio < 0.65:
        red.append(f"含数字段 {num_ratio:.0%} <65%，缺数第 {miss} 段（61% 实测 0 分）")
    elif num_ratio < 0.75:
        yellow.append(f"含数字段 {num_ratio:.0%} 在 65–75% 之间，缺数第 {miss[:8]} 段（实测 44–78 分，补到 76% 才稳）")

    if not seg_ok:
        yellow.append(f"段均 {seg_mean:.0f} 不在 36–56（一行一句会卡在 66–70，别再拆段）")

    # 黄线：无“我”的说明段（工具介绍必白，见 §1.25）
    dry = [i + 1 for i, p in enumerate(ps) if "我" not in p]
    if len(dry) >= 4:
        yellow.append(f"客观说明段 {len(dry)} 段（第 {dry[:8]} 段没有“我”）：改写成谁在哪天做了这件事")
    pair = []
    for i in range(len(ps) - 1):
        if ("我" not in ps[i]) and ("我" not in ps[i + 1]):
            pair.append(f"{i+1}–{i+2}")
    if len(pair) >= 2:
        yellow.append(f"疑似并列段 {len(pair)} 组（{', '.join(pair[:6])}）：遮住编号能互换位置就是清单体")

    # 信息
    if toolseg > 6:
        yellow.append(f"工具主语句 {toolseg} 段，超过 6 段就翻成“谁在哪天逼我换了它”")

    print("\n【红线】" + ("无" if not red else f"{len(red)} 条"))
    for x in red:
        print("  ✗ " + x)
    print("\n【黄线】" + ("无" if not yellow else f"{len(yellow)} 条"))
    for x in yellow:
        print("  ⚠ " + x)

    if red:
        print("\n预期档位：0–44%（红线在，必白，别投）")
    elif len(yellow) == 0:
        print("\n预期档位：76–100%（可投）")
    elif len(yellow) == 1:
        print("\n预期档位：52–80%（可投，或改完这一条再投）")
    else:
        print("\n预期档位：40–70%（建议改完再投）")

    print("\n【九闸】")
    sub = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "pass_check.py"), path],
                         capture_output=True, text=True)
    for line in sub.stdout.splitlines():
        if "未过" in line or "结论" in line:
            print("  " + line.strip())

    print("\n" + "-" * 54)
    print("0% 换骨架 / 40% 补数字 / 60–70% 改主语 / 80% 涨幅<100 字就收手")
    return 0 if not red else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
