#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第六关：抽象归纳 / 整齐排比（2026-12-04 实测出的中文强指纹）
用法: python3 parallel_check.py <稿> [--max 2]
判定: 命中处数 > max 即 FAIL
退出码: 0 通过 / 1 不通过

原理：Wan2.2 v8 在后 1/3 突然转白，切点正是
"空房、刚装完的、白天光线平的，交给它"——三项抽象分类。
同篇里"一条手穿模，一条脸糊，一条走不完"（三项具体事故）却是绿的。
结论：罚的不是排比，是"给人分类的抽象归纳框架"。
"""
import re, sys

def hits(t):
    out = []
    t = re.sub(r'\s+', '', t)
    # 1) 顿号三项以上，每项 ≤8 字（分类式列举）
    for m in re.finditer(r'([^，。！？；：]{1,8}、[^，。！？；：]{1,8}、[^，。！？；：]{1,10})', t):
        s = m.group(1)
        # 含数字/量词的具体列举放行（一条手穿模、一条脸糊）
        if not re.search(r'\d|一条|两条|第一|第二', s):
            out.append(('顿号三并列', s))
    # 2) "等X，等Y，等Z"
    for m in re.finditer(r'等[^，。！？；]{1,10}，等[^，。！？；]{1,10}，等[^，。！？；]{1,10}', t):
        out.append(('等字三连', m.group(0)))
    # 3) 三项同字结尾（的、都、了）
    for m in re.finditer(r'([^，。！？；]{2,10}的、[^，。！？；]{2,10}的、[^，。！？；]{2,10}的)', t):
        out.append(('三项同尾', m.group(1)))
    return out

def main():
    a = sys.argv[1:]
    if not a:
        print('用法: parallel_check.py <稿> [--max 1]'); return 1
    mx = 1
    if '--max' in a: mx = int(a[a.index('--max')+1])
    t = open(a[0], encoding='utf-8').read()
    h = hits(t)
    print(f'稿件 {len(re.sub(chr(92)+"s","",t))} 字 | 命中 {len(h)} 处 | 阈值 {mx}')
    for k, s in h:
        print(f'  [{k}] {s}')
    if len(h) > mx:
        print(f'\n结论: FAIL — {len(h)} 处抽象列举/排比 > {mx}。逐项拆成具体描述再提交。')
        return 1
    print('\n结论: PASS')
    return 0

if __name__ == '__main__':
    sys.exit(main())
