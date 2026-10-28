# -*- coding: utf-8 -*-
"""把「飞碟科技子页」导航块 + CSS 插入两个母页。
每次写入前先备份 .bak_subnav，幂等：已含 .subnav 则跳过。
"""
import io, os, shutil, hashlib

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)

PAGES = [
    'SEG充磁三明治_三种磁场仿真.html',
    'IGV飞碟_三环启动与月球航线.html',
]

CSS = u"""
/* ══ 子页导航（飞碟科技三页） ══ */
.subnav { display:flex; flex-wrap:wrap; gap:8px; align-items:stretch;
  margin:10px 0 0; padding:10px 12px; border:1px solid #cfd8e3;
  border-radius:10px; background:#f4f8ff; }
.subnav .snttl { flex:0 0 auto; align-self:center; font-size:13px;
  font-weight:700; color:#32425b; padding-right:6px; }
.subnav a.snlink { flex:1 1 280px; min-width:250px; display:block;
  padding:8px 11px; border:1px solid #d5dde8; border-radius:8px;
  background:#fff; text-decoration:none; color:#1b2534; line-height:1.45; }
.subnav a.snlink b { display:block; font-size:13.5px; color:#1b4d8f;
  font-weight:700; }
.subnav a.snlink i { display:block; font-style:normal; font-size:11.5px;
  color:#5a6b80; margin-top:3px; }
.subnav a.snlink:hover { border-color:#1b4d8f; background:#eef4ff; }
.subnav a.snlink em { font-style:normal; font-size:11px; color:#8a6d1f;
  background:#fdf6e3; border:1px solid #f0e0b0; border-radius:4px;
  padding:0 4px; margin-left:4px; }
</style>"""

BLOCK = u"""
<!-- ══════════════ 子页导航 · 飞碟科技三页（共建于 2026-10-11） ══════════════ -->
<div class="subnav">
  <span class="snttl">🔗 飞碟科技子页</span>
  <a class="snlink" href="飞碟科技横向对比_八体系共性解剖.html">
    <b>📊 八体系共性解剖</b>
    <i>把 IGV 与七家飞碟体系逐项横剖 —— TR-3B / Zamandayolculuk / Avril / Podkletnov / Cetin BAL 微波波导 / Kerr 曲速 / Hull「Toltec」配平。<em>7 视图</em></i>
  </a>
  <a class="snlink" href="飞碟工程图纸集_剖面与3D.html">
    <b>🖼 工程图纸集 · 63 张</b>
    <i>相关图片/ 中全部 63 张剖面图、尺寸链、3D 轴测、历史照片与手稿，按 8 组归位；点任一图可开原图。<em>9 视图</em></i>
  </a>
  <a class="snlink" href="曲速泡与场推进_WHIP-Kerr-微波波导.html">
    <b>🌀 曲速泡与场推进</b>
    <i>WHIP 公式链＋整表复算 / Kerr 环奇点 / 微波波导 TM₁₁ 类比 / Hull 配平表逐行对照，附本页自算的三处新发现。<em>8 视图</em></i>
  </a>
</div>
"""

ANCHORS = {
    'SEG充磁三明治_三种磁场仿真.html': u'  </div>\n  <nav class="tabs">\n',
    'IGV飞碟_三环启动与月球航线.html': u'  </div>\n</header>\n',
}


def main():
    for name in PAGES:
        p = os.path.join(ROOT, name)
        s = io.open(p, encoding='utf-8', newline='').read()
        s = s.replace(u'\r\n', u'\n').replace(u'\r', u'\n')
        if u'class="subnav"' in s:
            print(u'[skip] %s 已含 subnav' % name)
            continue
        shutil.copy2(p, p + '.bak_subnav')

        # 1) CSS
        assert s.count(u'</style>') >= 1, name
        i = s.index(u'</style>')
        s = s[:i] + CSS[1:] + s[i + len(u'</style>'):]

        # 2) HTML
        a = ANCHORS[name]
        assert s.count(a) == 1, (name, s.count(a))
        s = s.replace(a, u'  </div>\n' + BLOCK + a[len(u'  </div>\n'):])

        io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
        raw = io.open(p, 'rb').read()
        print(u'[ok] %-42s chars=%d CRLF=%d sha1=%s'
              % (name, len(s), raw.count(b'\r\n'),
                 hashlib.sha1(raw).hexdigest()[:12]))


if __name__ == '__main__':
    main()
