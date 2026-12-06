# -*- coding: utf-8 -*-
"""
朱雀一次过检预判器 v6（跨机器版）
- 纯标准库，无第三方依赖，Windows / macOS / Linux 同一份代码跑出同样结论
- 不含任何绝对路径、账号、额度、浏览器状态
- 用法：
    python pass_check.py 稿件.txt         # 单篇
    python pass_check.py 稿件1.txt 稿件2.txt
    python pass_check.py --dir 某个目录    # 目录内所有 .txt
    python pass_check.py --selftest       # 换电脑后先跑这个，验证阈值没漂
校准集：本机同模型版本（2026-11-26）实测 4 个 100%（1491/1496/1601/1102 字，单段全绿）、
        9 个 0–49%。阈值全部由实测反推，不依赖账号。
"""
import os, re, sys

HARD = r"\d+|\d+\.\d+|\d+%|\d+\.[GM]|#\w+|[A-Za-z]{2,}|\d+:\d{2}|\d+[万千]\d?"
FIX = ["改成","改到","重来","再传","再导","重开","换一个","删掉","去掉","退回","倒过来",
       "压到","重算","划掉","清掉","再跑","试了","关了","贴给","截出来","砍到","改回去"]
ERR = ["404","报错","红的","灰的","卡住","不动","不对","失败","不支持","白的","空页",
       "崩","断","转圈","停在","#VALUE","提示","卡","白","跳","错","慢","挤","露","穿"]
# 电脑操作语汇：朱雀把这类词当成"教程/AI"的指纹
JARGON = ["提示词","模型","HTML","html","flash","帧","参数","滑块","设置","界面","功能",
          "代码","网页","页面","标签","按钮","生成","接口","版本","安装","下载","运行",
          "测试","效果","输入框","浏览器","Chrome","D盘","C盘","根目录","刷新","双击",
          "文件","屏幕","重排","减掉","分辨率","像素","后缀","格式","渲染"]
EXPL = ["所以","其实","总之","因为","本质","意味着","值得","应该","往往","道理","答案",
        "可见","因此","关键在于","这才是","真正","而不是","我觉得","说明","证明","让人",
        "可以看出","才算","目的","为了"]
ENG_EXCLUDE = ("ai", "q", "d", "v")


def metrics(t):
    n = len(t)
    j = sum(t.count(x) for x in JARGON) * 100 / n
    wins = [t[i:i + 250] for i in range(0, n, 250)]
    jmax = max(sum(w.count(x) for x in JARGON) * 100 / len(w) for w in wins)
    hard = len(re.findall(HARD, t)) * 100 / n
    fix = sum(t.count(x) for x in FIX) * 100 / n
    err = sum(t.count(x) for x in ERR) * 100 / n
    sents = [s for s in re.split(r"[。！？!?\n]", t) if len(s.strip()) > 1]
    expl = sum(1 for s in sents if any(x in s for x in EXPL)) * 1000 / n

    eng = re.findall(r"[A-Za-z][A-Za-z0-9.+-]{1,}", t)
    eng_n = len([w for w in eng if w.lower() not in ENG_EXCLUDE])
    eng_cluster = 0
    for mm in re.finditer(r"[A-Za-z][A-Za-z0-9.+-]{1,}", t):
        seg = t[mm.start(): mm.start() + 60]
        names = [w for w in re.findall(r"[A-Za-z][A-Za-z0-9.+-]{1,}", seg)
                 if w.lower() not in ENG_EXCLUDE]
        if len(set(names)) >= 3:
            eng_cluster = 1
            break

    anchors = len(re.findall(r"[\d一二三四五六七八九十]+\s*(?:点|分钟|秒|号|帧|下|块|座)", t))
    paras = [x.strip() for x in t.split("\n") if len(x.strip()) > 12]
    dup = len(paras) - len(set(paras))
    return dict(n=n, jargon=j, jmax=jmax, hard=hard, fix=fix, err=err, expl=expl,
                sents=len(sents), avg=round(n / max(len(sents), 1), 1),
                dup=dup, dup_rate=dup * 100 / max(len(paras), 1),
                eng=eng_n, anchor=anchors, cluster=eng_cluster)


def gates_of(m):
    return [
        ("字数 850–1250（绿段封顶 800，超 1250 只是稀释分数）", 850 <= m["n"] <= 1250, "%d 字" % m["n"]),
        ("术语 ≤0.25/百字", m["jargon"] <= 0.25, "%.2f" % m["jargon"]),
        ("术语峰值 ≤0.90/250字窗", m["jmax"] <= 0.90, "%.2f" % m["jmax"]),
        ("修复动作 ≥0.50/百字", m["fix"] >= 0.50, "%.2f" % m["fix"]),
        ("解释句 ≤1.00/千字", m["expl"] <= 1.00, "%.2f" % m["expl"]),
        ("硬锚 ≥1.80 且 故障词 ≥0.60", m["hard"] >= 1.80 and m["err"] >= 0.60,
         "%.2f / %.2f" % (m["hard"], m["err"])),
        ("英文专名 ≤6 且无并列列举", m["eng"] <= 6 and m["cluster"] == 0,
         "%d 个，并列列举 %s" % (m["eng"], "有（硬指纹）" if m["cluster"] else "无")),
        ("时间/数量锚 ≥6", m["anchor"] >= 6, "%d 处" % m["anchor"]),
        ("无重复段落（结构体检）", m["dup"] == 0,
         "重复 %d 段（占 %.0f%%）" % (m["dup"], m["dup_rate"])),
    ]


def check(path):
    with open(path, encoding="utf-8") as f:
        t = f.read()
    m = metrics(t)
    gates = gates_of(m)
    ok = sum(1 for _, p, _ in gates if p)
    total = len(gates)
    print("=" * 60)
    print("稿件：" + os.path.basename(path))
    print("字数 %d｜句数 %d｜均句长 %.1f" % (m["n"], m["sents"], m["avg"]))
    print("-" * 60)
    for name, passed, note in gates:
        print("[%s] %-34s %s" % ("通过" if passed else "未过", name, note))
    print("-" * 60)
    if ok == total:
        print("结论：九闸全过 → 提交。这是 100% 画像（单段全绿的形态）。")
    else:
        print("结论：别提交。%d 项未过，按 SKILL.md 第 3 步优先级改，重跑到全过。" % (total - ok))
    return ok == total


def selftest():
    here = os.path.dirname(os.path.abspath(__file__))
    base = os.path.join(here, "samples")
    if not os.path.isdir(base):
        base = os.path.join(os.path.dirname(here), "assets", "samples")
    if not os.path.isdir(base):
        print("缺少 samples 目录，无法自检")
        return 1
    goods = sorted(os.path.join(base, f) for f in os.listdir(base) if f.startswith("范本"))
    bads = sorted(os.path.join(base, f) for f in os.listdir(base) if f.startswith("反例"))
    if not (goods and bads):
        print("samples 里缺范本或反例")
        return 1
    g = all([check(x) for x in goods])
    b = any([check(x) for x in bads])
    print("=" * 60)
    if g and not b:
        print("自检通过：范本放行、反例拦住。本机阈值与校准一致，可直接用。")
        return 0
    print("自检不通过：范本没过或反例被放行，说明阈值漂了——按 README 的重校准流程重测两份。")
    return 2


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if not argv:
        print("用法：python pass_check.py 稿件.txt | --dir 目录 | --selftest")
        return 1
    if argv[0] == "--selftest":
        return selftest()
    if argv[0] == "--dir":
        d = argv[1]
        files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(".txt"))
        res = [check(f) for f in files]
        print("共 %d 篇，%d 篇放行" % (len(files), sum(res)))
        return 0
    return 0 if all(check(p) for p in argv) else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
