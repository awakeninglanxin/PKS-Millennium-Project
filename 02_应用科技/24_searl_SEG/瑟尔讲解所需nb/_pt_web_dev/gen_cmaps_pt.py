# -*- coding: utf-8 -*-
"""勾股树网页的 colormap 段生成器。

把「频率弦投影」页那套已经核对过的 colormap 基础设施
（_fcp_web_dev/cmaps_gen.js：6 张 matplotlib 官方 256 级表 + 12 个按公开公式算的）
原样搬过来，再在最前面 INSERT 一个 `mmaRainbow`
—— 即本页默认的「Mathematica 风格彩虹」，控制点来自 ref.py 的 RAINBOW_STOPS。

这样做的好处：18 种配色的正确性已经在频率弦投影页核对过，这里不重复造。

用法： python gen_cmaps_pt.py            # 生成 cmaps_gen.js
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FCP = os.path.join(HERE, '..', '_fcp_web_dev', 'cmaps_gen.js')
OUT = os.path.join(HERE, 'cmaps_gen.js')

sys.path.insert(0, HERE)
from ref import RAINBOW_STOPS  # noqa: E402


def stops_js():
    """输出**归一化 0~1** 的控制点（不预先 ×255、更不取整）。

    这样 JS 侧的插值算式与 ref.py 的 rainbow() 运算顺序完全同序，
    浮点结果逐位一致；若在这里就 round(×255)，会把 121.89 压成 122，
    插值出来的中间值就与参考实现差开（实测 t=0.625 处 JS=161.5 / py=161）。
    """
    rows = []
    for t, c in RAINBOW_STOPS:
        rows.append('  [%.4f, [%s]]' % (t, ', '.join('%.10g' % v for v in c)))
    return '[\n' + ',\n'.join(rows) + '\n]'


EXTRA = '''
/* =====================================================================
   Mathematica 风格彩虹 —— 本页默认配色（勾股树原版用的是 ColorData["Rainbow"]）
   注意：Mathematica 的 Rainbow 数据「内置在内核里」，本机只装了免费版
   Wolfram Player（内核不对外求值），系统文件里也翻不到渐变的 RGB 数据
   （只有名字表与 X11 色表），所以这里用一组控制点拟合：走向一致、逐位不同。
   原始控制点见 _pt_web_dev/ref.py 的 RAINBOW_STOPS。
   ===================================================================== */
/* 控制点是归一化 0~1 的；插值式与 ref.py 的 rainbow() 同序，最后才 ×255，
   这样 JS 与 Python 的浮点结果逐位一致（只差最后的量化取整）。 */
const MMA_RAINBOW_STOPS = ''' + stops_js() + ''';

CMAPS.mmaRainbow = function (u) {
  u = cmCl(u);
  const S = MMA_RAINBOW_STOPS;
  for (let i = 1; i < S.length; i++) {
    if (u <= S[i][0]) {
      const a = S[i - 1], b = S[i];
      const k = (b[0] === a[0]) ? 0 : (u - a[0]) / (b[0] - a[0]);
      return [(a[1][0] + (b[1][0] - a[1][0]) * k) * 255,
              (a[1][1] + (b[1][1] - a[1][1]) * k) * 255,
              (a[1][2] + (b[1][2] - a[1][2]) * k) * 255];
    }
  }
  return S[S.length - 1][1].map(function (v) { return v * 255; });
};

/* 放到第一位（默认项） */
CMAP_ORDER.unshift('mmaRainbow');
CMAP_NOTE.mmaRainbow = 'Rainbow（Mathematica 风格·默认）';
'''


def main():
    src = open(FCP, 'rb').read().decode('utf-8')
    # EXTRA 必须在 CMAP_ORDER / CMAP_NOTE 定义**之后**执行（要用到 unshift），所以追加到文件末尾
    out = src.rstrip() + '\n\n' + EXTRA
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(out)
    print('写出 %s（%d 字节）' % (OUT, len(out.encode('utf-8'))))


if __name__ == '__main__':
    main()
