#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""magic31_api —— 门面，不含算法。别的项目只要这几句：

    import magic31_api as m
    m.ok(state)        # 31 条线全过 且 是 1..27 排列？
    m.broken(state)    # 破了哪几条线（空列表 = 通过）
    m.repair(state)    # 返回修正后的 27 个数；修不了返回 None
    m.make(7)          # 生成一个合法幻立方

state 就是长度 27 的整数列表，按 idx(x,y,z)=9x+3y+z 排。
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from magic31 import LINES31, check, fix, gen_magic, idx


def ok(state):
    """31 条线全过，且是 1..27 的排列。"""
    return check(state)["verdict"] == "pass"


def broken(state):
    """被破坏的线的编号列表。"""
    return [b["line"] for b in check(state)["lines_broken"]]


def repair(state, **kw):
    """改最少的格让 31 条线恢复（默认还要求修完是排列）。无解返回 None。"""
    plans = fix(state, LINES31, None, **kw)["plans"]
    return list(plans[0]["fixed"]) if plans else None


def make(seed=7):
    """生成一个合法幻立方。"""
    return gen_magic(seed)


def at(state, x, y, z):
    """按坐标取值。"""
    return state[idx(x, y, z)]
