# -*- coding: utf-8 -*-
"""正性裕度的稳定测量。

Q(f) = Σ_ρ |f̂(ρ)|² 是「零点上的 Gram 矩阵」，按定义半正定，没有相减抵消。
维数 K+1、支撑 L 的子空间上：
    margin(L,K) = λ_min / λ_max
它度量「正性还有多少余量」——即 Q ≥ 0 之后，下一次扰动要多小才能翻号。
"""
import json
import numpy as np
from weil_fft import FFTWeil

HERE = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\04_学术论文\23_黎曼假设证明"
zeros = np.array(json.load(open(HERE + r"\_web_zeros.json", encoding="utf-8")))
out = []
for L in (2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 14.0):
    en = FFTWeil(L)
    for K in (1, 2, 3, 4, 6, 8):
        M, parts = en.build(K)
        V = en.fhat_at(parts["H"], zeros)          # (K+1, 800)
        M0 = 2 * (V @ np.conj(V).T)                # 零点侧 Gram（正定无抵消）
        ev0 = np.linalg.eigvalsh(M0)
        evp = np.linalg.eigvalsh(M)
        out.append(dict(L=L, K=K, dim=K + 1,
                        margin=float(ev0[0] / ev0[-1]),
                        lmax0=float(ev0[-1]),
                        margin_prime=float(evp[0] / evp[-1]),
                        rel_gap=float(abs(ev0[0] - evp[0]) / ev0[-1])))
        print("L=%4.1f K=%d dim=%2d  margin=%.3e   prime-side=%.3e   relg=%.2e"
              % (L, K, K + 1, out[-1]["margin"], out[-1]["margin_prime"], out[-1]["rel_gap"]),
              flush=True)
json.dump(out, open("scan2.json", "w", encoding="utf-8"), indent=1)
print("saved")
