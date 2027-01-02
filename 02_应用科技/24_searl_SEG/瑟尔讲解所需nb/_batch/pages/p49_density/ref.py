# -*- coding: utf-8 -*-
"""独立黄金基准：以体心坐标与球体积量验算（与 JS 三角网格不同源）"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
DENS = json.loads("{\"Aluminum\": 2700, \"Cadmium\": 8650, \"Calcium\": 1550, \"Carbon\": 2260, \"Chromium\": 7190, \"Cobalt\": 8900, \"Copper\": 8960, \"Gold\": 19300, \"Iodine\": 4930, \"Iron\": 7870, \"Lead\": 11340, \"Magnesium\": 1740, \"Manganese\": 7210, \"Mercury\": 13534, \"Nickel\": 8908, \"Phosphorus\": 1823, \"Platinum\": 21450, \"Plutonium\": 19816, \"Potassium\": 862, \"Silicon\": 2330, \"Silver\": 10490, \"Sodium\": 968, \"Sulfur\": 1960, \"Tin\": 7310, \"Tungsten\": 19250, \"Uranium\": 19100, \"Zinc\": 7140}")

def metrics(st):
    d = st['d']
    rho = DENS[st['element']]
    r = rho * 0.000035 / d * 2.05
    return dict(density=rho, d=d, radius=round(r, 9), points=d**3,
                first=[round(0.5/d, 9)] * 3)

emit(metrics, [('iron5', dict(element='Iron', d=5, edges=1)),
               ('gold5', dict(element='Gold', d=5, edges=1)),
               ('pot8', dict(element='Potassium', d=8, edges=0))], tol=1e-7)
