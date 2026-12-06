#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三关：具体锚点对齐（anchor_check）
用法：
  python3 anchor_check.py 稿.txt --master 母版.txt
  python3 anchor_check.py --selftest
原理：母版每段里的"数字 / 英文专名或型号 / 引号内的具体词"是人味锚。
移植时把这些抽象掉（"叫 Docker"→"另一个东西"），宏观指标不变，朱雀会掉到 0%。
纯标准库，Win/Mac/Linux 一致。
"""
import re, sys, os, json

NUM = re.compile(r'\d+(?:\.\d+)?')
EN = re.compile(r'[A-Za-z][A-Za-z0-9._\-/]{1,}')
QUOTE = re.compile(r'[“"「]([^”"」]{1,20})[”"」]')
SECNO = re.compile(r'^[一二三四五六七八九十]+$')


def paras(text):
    out = []
    for blk in re.split(r'\n\s*\n', text):
        s = blk.strip()
        if not s or SECNO.match(s) or len(s) < 4:
            continue
        out.append(s)
    return out


def anchors(p):
    n = len(NUM.findall(p))
    e = len(set(x.lower() for x in EN.findall(p)))
    q = len(QUOTE.findall(p))
    return n, e, q


def report(draft, master, verbose=True):
    D, M = paras(draft), paras(master)
    if not M:
        print('[错误] 母版没切出段落'); return 1
    lost, rows = [], []
    for i, mp in enumerate(M):
        dp = D[i] if i < len(D) else ''
        mn, me, mq = anchors(mp)
        dn, de, dq = anchors(dp)
        m_tot, d_tot = mn + me + mq, dn + de + dq
        drop = m_tot >= 1 and d_tot == 0
        rows.append((i + 1, m_tot, d_tot, drop, mp[:18], dp[:18]))
        if drop:
            lost.append(i + 1)
    rate = len(lost) / max(len(M), 1)
    if len(D) != len(M):
        print('[提示] 段数不等：母版 %d 段 / 稿 %d 段，按序号对齐，可能有错位' % (len(M), len(D)))
    if verbose:
        print('段 母锚 稿锚 判定  母版开头 / 稿开头')
        for r in rows:
            print('%2d  %2d   %2d   %s   %s / %s' % (r[0], r[1], r[2], '掉锚' if r[3] else '  ok', r[4], r[5]))
    ok = rate <= 0.08
    print('-' * 60)
    print('[%s] 掉锚段 %d/%d（%.0f%%），阈值 ≤8%%' % ('通过' if ok else '不通过', len(lost), len(M), rate * 100))
    if lost:
        print('      掉锚段号：%s' % ','.join(map(str, lost)))
    print('结论：%s' % ('锚点对齐，可提交（仍需九闸+同构）' if ok else '有段落把母版的具体物名抽象掉了，先补回专名/数字再提交'))
    return 0 if ok else 2


def selftest():
    here = os.path.dirname(os.path.abspath(__file__))
    sd = os.path.join(here, '..', 'assets', 'samples')
    master = os.path.join(sd, '范本_100分_1220字.txt')
    if not os.path.exists(master):
        print('[跳过] 找不到母版，仅做自检'); return 0
    print('自检：母版对自己 —— 应 0 掉锚')
    return report(open(master, encoding='utf-8').read(), open(master, encoding='utf-8').read(), False)


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--selftest' in a:
        sys.exit(selftest())
    if '--master' not in a or len(a) < 3:
        print(__doc__); sys.exit(1)
    mi = a.index('--master')
    draft, master = a[0], a[mi + 1]
    sys.exit(report(open(draft, encoding='utf-8').read(), open(master, encoding='utf-8').read()))
