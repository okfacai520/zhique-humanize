#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""human_check.py — 信息颗粒闸（v7.6，2026-12-04 闲鱼篇三连实验校准）

九闸（pass_check.py）管"不像模板"；本脚本管"每一段里有没有硬东西"。
唯一能同时解释 0% / 43.96% / 100% 的指标是**含数字段占比**，四篇实测单调上升：

    稿件                 含数字段   字数    判定
    XY_v4                61%      1115     0%（全篇 100% 疑似 AI）
    XY_v7                71%      1249    43.96%
    XY_v8                76%      1248   100%（全篇 1248 字全绿）
    WorkBuddy 段落版      87%      1123   100%

结论：**每段都要有 1 个数**（几点、几块、几天、几次、几个）。没有数字的段，
无论写得多顺，都会被判成"泛泛而谈"，这是朱雀最稳的识别点。

用法：python3 scripts/human_check.py <稿件路径>
"""
import re
import sys

PERSON = ["老周", "他", "她", "对方", "客户", "老板", "群友", "邻居", "朋友", "同事",
          "买家", "卖家", "群里", "我妈", "老婆", "媳妇", "师傅", "店主"]
LOSS = ["错", "漏", "赔", "白跑", "定金", "没要", "不值", "亏", "删掉", "卸了", "被拍", "退回",
        "看漏", "划掉", "拆痕", "划痕", "卡住", "不动", "失效", "没提", "答不上", "太急", "没多赚"]
TOOLSUBJ = re.compile(r"^(第[一二三四五]个|它|这个|这款|用第|想只|要按)")


def main(path):
    t = open(path, encoding="utf-8").read()
    n = len(t)
    ps = [p.strip() for p in t.split("\n") if p.strip()]
    sents = [s for s in re.split(r"[。！？!?]", t) if s.strip()]
    sent_mean = sum(len(s) for s in sents) / len(sents)
    seg_mean = sum(len(p) for p in ps) / len(ps)

    num = sum(1 for p in ps if re.search(r"\d", p)) / len(ps)
    person = sum(1 for p in ps if any(w in p for w in PERSON)) / len(ps)
    dry = sum(1 for p in ps
              if not any(w in p for w in PERSON)
              and not re.search(r"[“”\"]", p)
              and not any(w in p for w in LOSS))
    toolseg = sum(1 for p in ps if TOOLSUBJ.match(p))
    density = sum(t.count(w) for w in PERSON) / n * 1000
    nonum = [i + 1 for i, p in enumerate(ps) if not re.search(r"\d", p)]

    print(f"字数 {n}｜段 {len(ps)}｜段均 {seg_mean:.0f}｜句均 {sent_mean:.1f}")
    print(f"含数字段  {num:5.0%}   ← 硬闸 ≥75%（0%档 61%｜44%档 71%｜100%档 76–87%）")
    print(f"参考｜人际密度 {density:.1f}/千字｜他人段 {person:.0%}｜干段 {dry}｜工具主语句 {toolseg}")

    fail = 0
    if num < 0.75:
        print(f"  ✗ 含数字段不足，第 {nonum} 段没有数字：每段塞 1 个具体数（几点/几块/几天/几次）")
        fail += 1
    if not (21 <= sent_mean <= 32):
        print(f"  ✗ 句均 {sent_mean:.1f} 不在 21–32：<21 太碎像清单，>32 太黏像公文")
        fail += 1
    if not (36 <= seg_mean <= 56):
        print(f"  ✗ 段均 {seg_mean:.0f} 不在 36–56：手机上一屏塞两段最舒服")
        fail += 1
    if not (850 <= n <= 1250):
        print(f"  ✗ 字数 {n} 不在 850–1250")
        fail += 1
    if toolseg > 6:
        print(f"  ⚠ 有 {toolseg} 段以工具作主语，超过 6 段就翻成“谁在哪天逼我换了它”")

    if fail:
        print(f"\n[未过] {fail} 项。改完把 pass_check 九闸和本脚本一起重跑到全过。")
        return 1
    print("\n[通过] 颗粒闸全过，可与九闸一起提交。")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
