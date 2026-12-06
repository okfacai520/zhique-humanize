#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第五关：结尾原创度（防"灯关掉风扇还在转"式复制）
用法: python3 tail_check.py <新稿> [--lib 母版目录] [--n 120] [--max 20]
判定: 新稿最后 n 字 与 母版库任一文件最后 n 字 的 4-gram 重合率 > 阈值 即 FAIL
"""
import os, re, sys, glob

def tail(p, n):
    t = re.sub(r'\s+', '', open(p, encoding='utf-8').read())
    return t[-n:]

def grams(t, k=4):
    return set(t[i:i+k] for i in range(len(t)-k+1))

def main():
    a = sys.argv[1:]
    if not a: print('用法: tail_check.py <新稿> [--lib 目录] [--n 120] [--max 20]'); return 1
    new = a[0]
    lib = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/samples')
    n, mx = 120, 20.0
    if '--lib' in a: lib = a[a.index('--lib')+1]
    if '--n' in a: n = int(a[a.index('--n')+1])
    if '--max' in a: mx = float(a[a.index('--max')+1])
    tn = tail(new, n); gn = grams(tn)
    rows = []
    for f in sorted(glob.glob(os.path.join(lib, '*.txt'))):
        if os.path.abspath(f) == os.path.abspath(new): continue
        tm = tail(f, n); gm = grams(tm)
        inter = len(gn & gm); base = min(len(gn), len(gm)) or 1
        rows.append((inter/base*100, os.path.basename(f), tm))
    if not rows: print('母版库为空'); return 0
    rows.sort(reverse=True)
    print(f'新稿结尾({len(tn)}字): {tn}')
    for r, nm, tm in rows[:3]:
        print(f'  [{"FAIL" if r>mx else "ok"}] {r:5.1f}%  {nm}')
    worst, wname, wtm = rows[0]
    if worst > mx:
        print(f'  母版结尾: {wtm}')
        print(f'\n结论: FAIL — 与《{wname}》结尾重合 {worst:.1f}% > {mx}%。换个收尾类型重写最后 3 句。')
        return 1
    print(f'\n结论: PASS — 最高 {worst:.1f}% <= {mx}%')
    return 0

if __name__ == '__main__':
    sys.exit(main())
