# -*- coding: utf-8 -*-
"""批量出图：9 几何 × 3 投影 = 27 张，ε 由 D_eff=1.50 判据定（见 pick_eps.py）"""
import json, os, sys, time
import numpy as np
import render2 as R
import eeqt_core as E

DST = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/06_36小时制历法/img/eeqt"
RES, NPTS = 1150, 60_000_000
ORDER = ["tetrahedron", "octahedron", "cube", "merkaba", "icosahedron",
         "dodecahedron", "rhombic_dodeca", "compound_32", "c60_full"]
PROJS = ["lambert", "ortho", "stereo"]


def main():
    eps = json.load(open("eps.json", encoding="utf-8"))
    only = sys.argv[1] if len(sys.argv) > 1 else None
    t0 = time.time()
    for g in ORDER:
        if only and g != only:
            continue
        dirs = np.asarray(E.GEOMETRIES[g][1](), float)
        for pj in PROJS:
            f = os.path.join(DST, f"{g}_{pj}.webp")
            if os.path.exists(f) and os.path.getsize(f) > 40000:
                print(f"skip {g}_{pj}", flush=True)
                continue
            e = eps[g][pj]
            NB, CB, SB = R.accum(dirs, e, pj, RES, 2, NPTS)
            rgb = R.tone(NB, CB, SB)
            R.save(rgb, f, os.path.join(DST, f"{g}_{pj}_t.webp"))
            print(f"{g:15s} {pj:8s} eps={e:.2f}  {time.time()-t0:6.1f}s", flush=True)
    print("ALL DONE", time.time() - t0)


if __name__ == "__main__":
    main()
