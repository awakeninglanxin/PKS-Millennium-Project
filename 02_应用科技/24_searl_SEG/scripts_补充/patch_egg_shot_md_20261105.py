# -*- coding: utf-8 -*-
"""v9.44 md 补充：公式总表 §10 清单加两行 + 新增 §11.10「右键出图三档底色」+ 更新文末版本行"""
import io, os, shutil

DIR = os.path.dirname(os.path.abspath(__file__))
MD = os.path.abspath(os.path.join(DIR, '..', 'koilon本体_蛋外鞘与anu', '_docs',
                                  '黄金极限蛋外鞘_v9公式总表_20261102.md'))

T1_OLD = "| `_chk_egg_width.py` | — | 758 / 1000 / 1300 px 无横向滚动 |"
T1_NEW = ("| `_probe_v9_seedgeom.py` | 36 | 赤道薄盘三参数（§11.9，含 ASI 截断守卫） |\n"
          "| `_probe_v9_shot.py` | 40 | 右键出图三档底色（§11.10，含像素级 mask 比对） |\n"
          "| `_chk_egg_width.py` | — | 758 / 1000 / 1300 px 无横向滚动 |")

SEC = """### 11.10 右键出图三档底色（v9.44，老师 2026-11-05）

老师原话：「这个页面我点击右键复制的图片的时候为什么变成了白色底图，
你需要做成右键有三种不同的选项可保存，有透明栅格，有白色底图或者黑色暗色底图。」

**根因**：主画布 `draw()` 每帧 `ctx.clearRect(0,0,W,H)` ⟹ 位图**全透明**，
屏幕上的底色来自 `#stage` 的 CSS 径向渐变。浏览器原生「复制图像」只拿位图，
⟹ 一张透明 PNG；粘进白底文档（Word / 聊天窗）就显示成白底。而 DOM 上的
HUD 读数、右下图例、左下子午剖面**根本不在图里**（它们是 DOM，不是画布内容）。

三档定义（`__eggShot.make(mode)`，合成 = 铺底 + `drawImage(cv,0,0)`，位图像素 1:1）：

| 档 | 底色 | 画布内容 | 文件名 |
|---|---|---|---|
| `alpha` 透明 | 不填（alpha≡0） | 原图 1:1 | `koilon_egg_transparent_<W>x<H>.png` |
| `white` 白底 | `#ffffff` 实底 | **压暗版** $0.46\\times$ | `koilon_egg_white_<W>x<H>.png` |
| `dark` 暗底 | $\\mathrm{radial}(\\#10162b \\to \\#05060c)$ | 原图 1:1 | `koilon_egg_dark_<W>x<H>.png` |

交互：`#cv` 上 `contextmenu` 被接管（`preventDefault`），菜单出在鼠标处（越界自动夹回），
每档两个按钮（复制 / 存）。复制走 `ClipboardItem` 收 `Promise<Blob>` 的写法
—— `write()` 仍在手势同步段里被调用，不会因 `toBlob` 的回调丢掉 transient activation；
剪贴板不可用（非安全上下文 / 权限被拒）时自动降级为下载。点别处 / Esc / 滚轮 / `resize` 关闭。

**白底为什么必须压暗**：蛋壳网格是近白色画的。直接 source-over 到白底，
$(1-a)\\times(255-255)=0$ ⟹ **整个外壳隐形**，白底档等于废档（首版实测就是这样，
导出图里只剩金/青几条丝线）。所以白底档贴的是 `brightness(0.46)` 处理过的线稿副本。

系数不是拍的：

$$K=\\frac{\\mathrm{sRGB}\\big(\\tfrac{1.05}{4.5}-0.05\\big)}{255}=\\frac{117.6}{255}=0.461\\;\\Rightarrow\\;K=0.46$$

$4.5$ 是 WCAG AA 正文对比度下限；白底 $L=1$，$(1.05/4.5)-0.05=0.18333$ 是允许的最大
前景相对亮度；线性转 sRGB 得 $0.4616$，8 bit 即 $118$。白线 $255\\to118$，
在白底上对比度正好 $4.5{:}1$，色相不变（金仍金、青仍青）。

**验收**：`_probe_v9_shot.py` **40 OK / 0 FAIL**，六条变异各精确翻红：

| 变异 | 打中的判据 |
|---|---|
| m1 白底改 `#fafafa` | C2（角像素 250,250,250） |
| m2 暗底渐变内外对调 | C4（内圈 11.2 < 角落 18.2） |
| m3 白底忘记压暗 | C13（亮线命中 1.000 → 0.637） |
| m4 去掉 `preventDefault()` | B1（原生菜单不再被拦） |
| m5 透明档偷填白 | C1 / C6 / C10 / C12（同一事实的四个侧面） |
| m6 文件名丢尺寸 | E5 |

🔴 **判据口径两次翻车（比代码更值得记）**：

1. 第一版 mask 用「该档图 − 该档自带背景」自己判，这个偏差**量纲随底色变**：
   透明档差的是 $a\\times255$，白底档差的是 $(1-a)(255-\\text{色})$。同一根弱线
   三档算出三个数 ⟹ ink 13480 / 7137 / 9727、IoU 0.53，**看着像实现坏了，其实是判据自己漂**。
   正解：mask 从**原画布 alpha** 取，三档共用同一个 mask，再分别数
   `hit`（该画的画了）与 `dirty`（不该画的没乱画）。
2. 「空白」不能定义成 $\\alpha>24$：$\\alpha\\in(2,24]$ 那圈抗锯齿弱内容会被判成
   「不该有东西」⟹ dirty 假红 5440 点。**空白必须严格是 $\\alpha=0$**。

**边界**：导出图只含画布里的几何与丝线。左上 HUD（λ、S、Z、CFL…）、右下图例、
左下子午剖面都是 DOM 覆盖层，不在图内 —— 菜单底部那句就是明写这件事，
免得有人以为拿到了整页截图。

---

"""

TAIL_OLD = "*文档 v1.5 · 2026-11-02 · 对应页面 v9.41b（462,583 B · LF · md5 `82a1cb8be5`）*"
TAIL_NEW = ("*文档 v1.6 · 2026-11-05 · 对应页面 v9.44（487,317 B · LF · md5 `842a5c70ee18`）*")

ANCHOR = "---\n\n## 12. 已知边界（诚实清单）"


def main():
    s = io.open(MD, 'r', encoding='utf-8').read()
    assert '\r\n' not in s, 'md 有 CRLF'
    assert s.count(T1_OLD) == 1
    assert s.count(ANCHOR) == 1, s.count(ANCHOR)
    assert s.count(TAIL_OLD) == 1
    assert '## 11.10' not in s

    out = s.replace(T1_OLD, T1_NEW, 1)
    out = out.replace(ANCHOR, SEC + ANCHOR, 1)
    out = out.replace(TAIL_OLD, TAIL_NEW, 1)

    assert out.count('### 11.10 右键出图三档底色') == 1
    assert out.count('_probe_v9_shot.py') == 2      # 清单 + 验收段
    assert out.count('842a5c70ee18') == 1
    for must in ['WCAG AA', 'brightness(0.46)', 'IoU 0.53', 'alpha=0', 'HUD']:
        assert must in out, must
    back = out.replace(T1_NEW, T1_OLD, 1).replace(SEC, '', 1).replace(TAIL_NEW, TAIL_OLD, 1)
    assert back == s, '回滚不一致'

    io.open('_tmp_md.html', 'w', encoding='utf-8', newline='\n').write(out)
    assert io.open('_tmp_md.html', 'r', encoding='utf-8').read() == out
    print('delta %+d chars' % (len(out) - len(s)))
    shutil.copyfile('_tmp_md.html', MD)
    print('written %d bytes' % os.path.getsize(MD))


if __name__ == '__main__':
    main()
