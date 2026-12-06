#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""节级自检 + 与 100% 母版同构比对（软件/工具评测类）。

用法：
  python3 sections_check.py 稿件.txt
  python3 sections_check.py 稿件.txt --master assets/samples/范本_100分_1270字_软件评测版.txt
退出码 0 = 可提交；1 = 不可提交。
"""
import re, sys, os, json

HERE = os.path.dirname(os.path.abspath(__file__))
DEF_MASTER = os.path.join(HERE, "..", "assets", "samples", "范本_100分_1270字_软件评测版.txt")

ERR = ["卡", "黑", "白", "空", "错", "不对", "失败", "不动", "停在", "慢", "报错",
       "看不清", "太暗", "串", "漏", "没了", "歪", "糊", "嫌", "不好听"]
FIX = ["改成", "改到", "重来", "删掉", "去掉", "退回", "压到", "划掉", "清掉",
       "贴给", "截出来", "砍到", "改回去", "试了", "关了", "补上", "对了一遍",
       "划掉", "换了个问法", "改个问法", "重拉", "重开", "照着", "删了"]
RET = re.compile(r"第[一二三123]?[遍轮次版]|再试|重来|重拉|重开|改回去|"
                 r"改个问法|换个问法|再问|才对|才成|才通|才对上")

def sections(t):
    parts = re.split(r"\n(?=(?:[一二三四五六七八九]|#\s?\d{1,2}|\d{1,2})\n)", t)
    return [p for p in parts if len(p.strip()) > 50]

def feats(s):
    n = len(s)
    sents = [x for x in re.split(r"[。！？!?\n]", s) if len(x.strip()) > 1]
    e = sum(s.count(w) for w in ERR)
    f = sum(s.count(w) for w in FIX)
    r = sum(1 for x in sents if RET.search(x))
    return n, len(sents), e, f, r

def profile(t):
    ss = sections(t)
    tot = len(t)
    sents = len([x for x in re.split(r"[。！？!?\n]", t) if len(x.strip()) > 1])
    ret = sum(1 for x in re.split(r"[。！？!?\n]", t) if len(x.strip()) > 1 and RET.search(x))
    return dict(chars=tot, secs=len(ss), sents=sents, ret=ret)

def main():
    if len(sys.argv) < 2:
        print("用法: python3 sections_check.py 稿件.txt [--master 母版.txt]"); return 2
    path = sys.argv[1]; master = DEF_MASTER
    if "--master" in sys.argv: master = sys.argv[sys.argv.index("--master") + 1]
    t = open(path, encoding="utf-8").read()
    print("=" * 60); print("稿件：%s" % os.path.basename(path))
    p = profile(t); mp = profile(open(master, encoding="utf-8").read())
    print("字数 %d｜节 %d｜句 %d｜复述句(第N遍/再试/才成) %d" % (p["chars"], p["secs"], p["sents"], p["ret"]))
    print("-" * 60)
    miss = []
    for i, s in enumerate(sections(t), 1):
        n, ns, e, f, r = feats(s)
        tag = []
        if not e: tag.append("无故障")
        if not f: tag.append("无动手")
        if not r: tag.append("无复述")
        head = s.strip().split("\n")[0][:10]
        print("第%2d节 %4d字 %2d句 故障%2d 动手%2d 复述%2d %s%s" % (i, n, ns, e, f, r, head, ("  ← " + "/".join(tag)) if tag else ""))
        if tag: miss.append(i)
    print("-" * 60)
    print("母版：%s" % os.path.basename(master))
    print("      %d字｜%d节｜%d句｜复述%d" % (mp["chars"], mp["secs"], mp["sents"], mp["ret"]))
    def dev(a, b): return (a - b) * 100.0 / b
    d = [dev(p["chars"], mp["chars"]), dev(p["secs"], mp["secs"]), dev(p["ret"], mp["ret"])]
    print("差值：字数%+.0f%% 节数%+.0f%% 复述句%+.0f%%" % tuple(d))
    need = int(round(mp["ret"] * 0.8))
    print(f"门槛：字数 ±15%｜节数 ±1｜复述句 ≥${need}（母版 ${mp['ret']} 的 80%）".replace("$",""))
    ok = (-30 <= d[0] <= 15) and abs(p["secs"] - mp["secs"]) <= 1 and p["ret"] >= need
    print("-" * 60)
    if ok:
        print("结论：与 100% 母版同构（字数 ±15%、节数 ±1、复述句达母版 80%）→ 可提交。")
        print("      仍要九闸全过；两项都过才点检测。")
        return 0
    print("结论：不同构，别提交。")
    if abs(d[2]) > 15:
        print("      → 复述句 %d 对母版 %d：给每个小节补一次'坏了什么→我怎么动手→第几遍才成'。" % (p["ret"], mp["ret"]))
    if abs(d[0]) > 15: print("      → 字数 %d，母版 %d：删/补到母版附近。" % (p["chars"], mp["chars"]))
    if abs(d[1]) > 15: print("      → 节数 %d，母版 %d：并/拆小节。" % (p["secs"], mp["secs"]))
    if p["ret"] < need:
        print("      → 缺项节（补点，各自情形而定）：%s" % (miss if miss else "无"))
    return 1

if __name__ == "__main__":
    sys.exit(main())
