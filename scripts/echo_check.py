#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第四关：原创度（防照搬母版）
用法: python3 echo_check.py <新稿> [--lib 母版目录] [--max 15]
判定: 与母版库任一文件 4-gram 重合率 > 阈值 即 FAIL
退出码: 0 通过 / 1 不通过
"""
import os, re, sys, glob

def norm(p):
    return re.sub(r'\s+', '', open(p, encoding='utf-8').read())

def grams(t, n=4):
    return set(t[i:i+n] for i in range(len(t)-n+1))

def main():
    args = sys.argv[1:]
    if not args:
        print('用法: echo_check.py <新稿> [--lib 目录] [--max 15]'); return 1
    new = args[0]
    lib = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/samples')
    mx = 15.0
    if '--lib' in args: lib = args[args.index('--lib')+1]
    if '--max' in args: mx = float(args[args.index('--max')+1])
    if not os.path.exists(new):
        print('找不到稿件:', new); return 1
    tn = norm(new); gn = grams(tn)
    rows = []
    for f in sorted(glob.glob(os.path.join(lib, '*.txt'))):
        if os.path.abspath(f) == os.path.abspath(new): continue
        gm = grams(norm(f))
        inter = len(gn & gm); base = min(len(gn), len(gm)) or 1
        rows.append((inter/base*100, inter, os.path.basename(f)))
    if not rows:
        print('母版库为空，跳过'); return 0
    rows.sort(reverse=True)
    worst, hits, name = rows[0]
    # 输出最像的 3 个 + 共同长片段样例
    print(f'稿件 {len(tn)} 字 | 母版库 {len(rows)} 篇 | 阈值 {mx}%')
    for r, h, n in rows[:3]:
        flag = 'FAIL' if r > mx else 'ok'
        print(f'  [{flag}] {r:5.1f}%  ({h})  {n}')
    # 抽最长共同片段
    tm = norm(os.path.join(lib, name))
    g2 = grams(tm); common = gn & g2
    best = ''
    for s in list(common)[:4000]:
        i = 0
        while (s[:len(s)-i] if i else s) in common and len(s)-i > len(best):
            i += 1
        cand = s[:len(s)-i+1] if i else s
        if len(cand) > len(best): best = cand
        if len(best) > 30: break
    if len(best) >= 8:
        print(f'  最长共同片段({len(best)}字): {best}')
    if worst > mx:
        print(f'\n结论: FAIL — 与《{name}》重合 {worst:.1f}% > {mx}%，句子搬得太多了，重写。')
        return 1
    print(f'\n结论: PASS — 最高重合 {worst:.1f}% <= {mx}%')
    return 0

if __name__ == '__main__':
    sys.exit(main())
