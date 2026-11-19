# -*- coding: utf-8 -*-
"""对拍：M[0,0]（极点+arch+素数） vs Σ_ρ |f̂(γ)|²（800 个零点）。"""
import json
import numpy as np
from weil_fft import FFTWeil

HERE = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\04_学术论文\23_黎曼假设证明"
zeros = np.array(json.load(open(HERE + r"\_web_zeros.json", encoding="utf-8")))

for L in (2.0, 3.0, 4.0, 6.0):
    en = FFTWeil(L)
    M, parts = en.build(0)
    fh = en.fhat_at(parts["H"], zeros)[0]
    zs = float(np.sum(np.abs(fh) ** 2))
    q = float(M[0, 0])
    print("L=%.0f  Q=%.10e  zeros=%.10e  diff=%.2e  [pole=%.6f arch=%.6f prime=%.6f]"
          % (L, q, zs, q - zs, parts["pole"][0, 0], parts["arch"][0, 0], parts["prime"][0, 0]))
