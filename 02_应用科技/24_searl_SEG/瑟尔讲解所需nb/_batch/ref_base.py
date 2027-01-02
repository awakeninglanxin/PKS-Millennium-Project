# -*- coding: utf-8 -*-
"""通用黄金基准发射器：各页 ref.py 只写独立数学，统一输出 expect.json"""
import os, json, math, inspect

def emit(metrics_fn, cases, tol=1e-7, out=None, precheck=None):
    if precheck: precheck()
    data = {'tol': tol, 'cases': []}
    for name, state in cases:
        data['cases'].append(dict(name=name, state=state, values=metrics_fn(state)))
    if out is None:
        out = os.path.join(os.path.dirname(os.path.abspath(inspect.stack()[1].filename)), 'expect.json')
    json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print('GOLDEN PASS: %d cases, %d bytes' % (len(data['cases']), os.path.getsize(out)))
    return data
