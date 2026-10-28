# -*- coding: utf-8 -*-
"""
ref_render.py —— Frequency Chord Projection 参考渲染

严格逐字复刻 圆内多分割反射线FrequencyChordProjection-author.nb 里的 Manipulate：

  Manipulate[With[{k = ka - 1},
    Graphics[{{Black, Line@#[[1]], White, Line@#[[2]]} &[
       Transpose@Table[With[{ct=Cos[t], st=Sin[t]},
         With[{u = N[({ct,st} - {Cos[-k t + z], Sin[-k t + z]})]},
          With[{v = Norm[u]},
           With[{w = If[v > 0, u/v, u]},
            {{{ct,st} - s w, {ct,st}},        (* 黑段：中点 P 出发，朝 Q 方向走 s *)
             {{ct,st}, {ct,st} + s w}}]]]],  (* 白段：中点 P 出发，背 Q 方向走 s *)
         {t, -Pi + Pi/res, Pi, 2 Pi/res}]],
      If[tf, {Red, Circle[]}, {}]},
     PlotRange -> (s + 1) 1.05, Background -> g, ImageSize -> {320, 320}]],
    {{ka, 6, "frequency"}, 1, 12, 1, ...},          (* k = ka-1 *)
    {{res, 120, "line segments"}, 12, 360, 1, ...}, (* 采样点数 *)
    {{s, 2, "lengths"}, 0, 4, ...},                 (* 半段长 *)
    {{z, 0, "rotation"}, 0, 2 Pi, ...},             (* 旋转 *)
    {{g, Gray, "background"}, Red, ...},            (* 背景色 *)
    {{tf, False, "circle"}, {True, False}, ...}]    (* 单位圆 *)

注：Mathematica 是「先把全部黑段画完，再画全部白段」⇒ 白段会覆盖先前黑段，
    这个绘制顺序是图案成型的关键，不能改成逐条黑白交替。
"""
import math
from PIL import Image, ImageDraw

MM = 1  # 线宽（与原版 320px 画布上的细线相当）


def sample_segments(ka=6, res=120, s=2.0, z=0.0):
    """返回 [(黑段起点, 中点P, 白段终点), ...]，与 nb 的 Table 逐项对应。"""
    k = ka - 1
    step = 2 * math.pi / res
    t0 = -math.pi + math.pi / res
    out = []
    # Mathematica Table[{t, a, b, step}] 含 a、不含超界的 b ⇒ res 个点
    for i in range(res):
        t = t0 + i * step
        if t > math.pi + 1e-12:
            break
        ct, st = math.cos(t), math.sin(t)
        P = (ct, st)
        Q = (math.cos(-k * t + z), math.sin(-k * t + z))
        ux, uy = P[0] - Q[0], P[1] - Q[1]
        v = math.hypot(ux, uy)
        if v > 0:
            wx, wy = ux / v, uy / v
        else:
            wx, wy = ux, uy                      # If[v>0, u/v, u]：v=0 时退化为 u
        out.append(((P[0] - s * wx, P[1] - s * wy), P, (P[0] + s * wx, P[1] + s * wy)))
    return out


def render(ka=6, res=120, s=2.0, z=0.0, bg=(128, 128, 128), circle=False,
           px=640, lw=None, bgc=None, fgc=None):
    """bg 为背景 RGB；circle=True 时按原版画红色单位圆。px 为输出边长。"""
    lw = MM if lw is None else lw
    W = px
    half = (s + 1) * 1.05                        # PlotRange -> (s+1)*1.05
    sc = (W / 2) / half

    def T(p):                                    # 数学坐标 → 像素（y 轴翻转）
        return (W / 2 + p[0] * sc, W / 2 - p[1] * sc)

    im = Image.new('RGB', (W, W), bg)
    d = ImageDraw.Draw(im)
    segs = sample_segments(ka, res, s, z)

    black = fgc if fgc else (0, 0, 0)
    for a, _b, _c in segs:                       # 顺序 1：全部黑段
        d.line([T(a), T(_b)], fill=black, width=lw)
    for _a, b, c in segs:                        # 顺序 2：全部白段（覆盖黑段）
        d.line([T(b), T(c)], fill=(255, 255, 255), width=lw)
    if circle:                                   # 原版 If[tf,{Red,Circle[]},{}]
        d.ellipse([W / 2 - sc, W / 2 - sc, W / 2 + sc, W / 2 + sc],
                  outline=(255, 0, 0), width=max(1, lw))
    return im


if __name__ == '__main__':
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    cases = [
        ('A_默认_ka6_res120_s2', dict()),
        ('B_ka12_res360_s2', dict(ka=12, res=360)),
        ('C_ka3_res180_s3', dict(ka=3, res=180, s=3.0)),
        ('D_ka1_res120_s2', dict(ka=1)),
        ('E_ka2_res60_s1_z1.57', dict(ka=2, res=60, s=1.0, z=math.pi / 2)),
        ('F_ka7_res84_s4_圆', dict(ka=7, res=84, s=4.0, circle=True)),
    ]
    for name, kw in cases:
        im = render(px=420, **kw)
        p = os.path.join(here, 'ref_' + name + '.png')
        im.save(p)
        print('✔', os.path.basename(p), im.size)
