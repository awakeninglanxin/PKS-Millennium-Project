# -*- coding: utf-8 -*-
"""蛋外鞘 v9.9d：老师 2026-11-01 22:44 的四项默认值 / 节奏调整。

① R 扫描 GIF：R 越小停得越久（从 0 慢慢长出来，接近 5 时快速掠过）
      delay(R) = DMIN + (DMAX−DMIN)·(1 − R/5)^1.4
      R=0 → 400 ms/帧，R=5 → 80 ms/帧，一轮约 11 s（原来是恒 100 ms、一轮 5.1 s）
② m=1 相位速率 ω₁ 默认 0（静态偶极）
③ r_c · 公转正则 默认 0（滑条下限也从 0.05 放开到 0）
④ 粒子数 N 默认 18（「标准」档同步改成 18,20，否则点一下就跳回 28）

⚠️ r_c=0 的安全性已核：RC 只出现在 `rho+RC` 里，不做除数；
   ρ→0 时 w 由 WMAX=0.30/dt 截断（自由内落档），不会溢出。
"""
import argparse
import hashlib
import os
import sys

MARK = "RSC_DMAX".encode("utf-8")

PATCHES = [
    # ① 帧延时
    ("RSC 常量",
     "var RSC_N=51, RSC_STEP=0.1, RSC_PX=512, RSC_DELAY=10, RSC_STILL=3, RSC_MAXW=150;",
     "var RSC_N=51, RSC_STEP=0.1, RSC_PX=512, RSC_DELAY=10, RSC_STILL=3, RSC_MAXW=150;\n"
     "/* 帧停留（老师 2026-11-01）：R 越小停得越久 —— 从 0 慢慢长出来，接近 5 时快速掠过。\n"
     "   delay(R) = RSC_DMIN + (RSC_DMAX-RSC_DMIN)·(1-R/5)^1.4\n"
     "   R=0 → 400 ms，R=5 → 80 ms，一轮合计约 11 s（旧版恒 100 ms、一轮 5.1 s）。 */\n"
     "var RSC_DMIN=8, RSC_DMAX=40, RSC_DPOW=1.4;", 1),
    ("帧延时生成",
     "  var frames=c.frames, gw=c.gw, dl=[], i;\n"
     "  for(i=0;i<frames.length;i++) dl.push(RSC_DELAY);",
     "  var frames=c.frames, gw=c.gw, dl=[], i;\n"
     "  /* 非线性节奏：R 从 0 起步时每帧停 400 ms，到 R=5 只剩 80 ms。\n"
     "     c.vals 就是这一轮实际用的 R 序列（0,0.1,…,5.0），所以节奏与画面严格同步。 */\n"
     "  for(i=0;i<frames.length;i++){\n"
     "    var vv=(c.vals&&c.vals[i])||0, tt=Math.max(0,Math.min(1,vv/5));\n"
     "    dl.push(Math.round(RSC_DMIN+(RSC_DMAX-RSC_DMIN)*Math.pow(1-tt,RSC_DPOW)));\n"
     "  }", 1),

    # ② ω₁ 默认 0
    ("vM1W 读数",
     '<div class="lab"><span>m=1 相位速率 ω₁</span><span class="v" id="vM1W">0.30</span></div>',
     '<div class="lab"><span>m=1 相位速率 ω₁</span><span class="v" id="vM1W">0.00</span></div>', 1),
    ("sM1W 滑条",
     '<input type="range" id="sM1W" min="0" max="0.9" step="0.01" value="0.3">',
     '<input type="range" id="sM1W" min="0" max="0.9" step="0.01" value="0">', 1),
    ("P.M1WR",
     "       M1:0,M1WR:0.3,M1PH:0,\n       /* 刀瓣场（可选，默认关）：NBL",
     "       M1:0,M1WR:0,M1PH:0,\n       /* 刀瓣场（可选，默认关）：NBL", 1),
    ("R.M1WR",
     "       M1:0,M1WR:0.3,M1PH:0,\n       /* 刀瓣场（可选，默认关 ⟹",
     "       M1:0,M1WR:0,M1PH:0,\n       /* 刀瓣场（可选，默认关 ⟹", 1),

    # ③ r_c 默认 0
    ("vRC 读数",
     '<div class="lab"><span>r<sub>c</sub> · 公转正则</span><span class="v" id="vRC">0.220</span></div>',
     '<div class="lab"><span>r<sub>c</sub> · 公转正则</span><span class="v" id="vRC">0.000</span></div>', 1),
    ("sRC 滑条",
     '<input type="range" id="sRC" min="0.05" max="0.6" step="0.001" value="0.22">',
     '<input type="range" id="sRC" min="0" max="0.6" step="0.001" value="0">', 1),
    ("P.RC",
     "var P={R:4,J:19.8,OM0:9.6,RC:0.22,RJ:0.17,EPS:0.055,",
     "var P={R:4,J:19.8,OM0:9.6,RC:0,RJ:0.17,EPS:0.055,", 1),
    ("R.RC",
     "       J:19.8,OM0:9.6,RC:0.22,RJ:0.17,EPS:0.055,",
     "       J:19.8,OM0:9.6,RC:0,RJ:0.17,EPS:0.055,", 1),

    # ④ N 默认 18
    ("vNP 读数",
     '<div class="lab"><span>粒子数 N</span><span class="v" id="vNP">28</span></div>',
     '<div class="lab"><span>粒子数 N</span><span class="v" id="vNP">18</span></div>', 1),
    ("sNP 滑条",
     '<input type="range" id="sNP" min="0" max="420" step="1" value="28">',
     '<input type="range" id="sNP" min="0" max="420" step="1" value="18">', 1),
    ("R.np",
     "       np:28,span:20,dt:2.2e-3,stride:6,budget:22,",
     "       np:18,span:20,dt:2.2e-3,stride:6,budget:22,", 1),
    ("标准档",
     '<button class="gh on" data-q="28,20">标准</button>',
     '<button class="gh on" data-q="18,20">标准</button>', 1),
]


def stats(tag, b):
    print("  %-10s %d B · LF %d · md5 %s"
          % (tag, len(b), b.count(b"\n"), hashlib.md5(b).hexdigest()[:10]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    p = a.file
    if not os.path.isfile(p):
        print("FAIL 文件不存在"); return 2
    b = open(p, "rb").read()
    stats("改前", b)
    if MARK in b:
        print("ALREADY-DONE：已有 RSC_DMAX"); return 0
    nb = b
    for name, old, new, want in PATCHES:
        o = old.encode("utf-8"); n = nb.count(o)
        if n != want:
            print("FAIL 锚点[%s] 出现 %d 次（应为 %d）" % (name, n, want)); return 3
        nb = nb.replace(o, new.encode("utf-8"))
        print("  ✓ %-14s ×%d" % (name, want))
    stats("改后", nb)
    if a.dry:
        print("DRY-RUN：未落盘"); return 0
    with open(p, "r+b") as f:
        f.seek(0); f.write(nb); f.truncate()
    print("已落盘")
    return 0


if __name__ == "__main__":
    sys.exit(main())
