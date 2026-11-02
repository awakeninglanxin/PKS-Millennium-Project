# -*- coding: utf-8 -*-
"""_patch_orbit_play.py —— seg_orbit_spin 融合①：默认自动播放（2026-11-02）

老师反馈「这没有动图啊」：实测 `paused=true, speed=0` ⟹ c2d 两帧 hash 完全相同，
打开就是一张静图。改为默认播放（speed=0.6），并把 ⏯ 按钮做成有文字的
「⏸ 暂停 / ▶ 播放」随状态联动；标题「3D等角投影」改为「剖面正视」——
c3dv 实际画的是 2D 正视图（drawFront 静态剖面），名不副实。
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/scripts_补充/seg_orbit_spin.html")

PAIRS = [
    # ① 标题：说清楚两个视图到底是什么
    ('<h1>SEG / IGV 文档物理引擎 · 2D俯视 + 3D等角投影 · 质量推荐</h1>',
     '<h1>SEG / IGV 文档物理引擎 · 2D 俯视 + 剖面正视（双视图）· 质量推荐</h1>',
     '标题'),
    # ② 播放按钮 → 带状态文字
    ('<button onclick="paused=!paused">⏯</button>',
     '<button id="btnPlay" onclick="togglePlay()" title="空格/点击画布也可切换">⏸ 暂停</button>',
     '播放按钮'),
    # ③ 初始显示速度 0.6x（原为 0x）
    ('<span id="spd" style="font-size:.65em;color:#8899bb">0x</span>',
     '<span id="spd" style="font-size:.65em;color:#8899bb">0.6x</span>',
     '速度显示'),
    # ④ 默认就是播放态（关键：paused=true⟹静图）
    ("let devKey='SEG',schemeId=9,cfg=ALL_CFGS[0],geo,angle=0,viewYaw=0,"
     "viewYawAuto=true,speed=0,paused=true,showTrajectory=true,showSpiral=true,"
     "showBSpiral=true,curveMode='catmull';",
     "let devKey='SEG',schemeId=9,cfg=ALL_CFGS[0],geo,angle=0,viewYaw=0,"
     "viewYawAuto=true,speed=0.6,paused=false,showTrajectory=true,showSpiral=true,"
     "showBSpiral=true,curveMode='catmull';",
     '默认播放态'),
    # ⑤ 播放/暂停与状态文字同步（c2d 点击、空格都会改 paused ⟹ 统一漏斗）
    ('(function frame(){draw2D();drawFront();requestAnimationFrame(frame);})();',
     "function togglePlay(){paused=!paused;if(!paused&&speed===0){speed=0.6;}syncPlay();}\r\n"
     "var __pz=null,__spv=null;\r\n"
     "function syncPlay(){if(__pz===paused&&__spv===speed)return;__pz=paused;__spv=speed;"
     "var b=document.getElementById('btnPlay');"
     "if(b){var t=paused?'▶ 播放':'⏸ 暂停';if(b.textContent!==t)b.textContent=t;}\r\n"
     "  var s=document.getElementById('spd');"
     "if(s){var v=(+speed.toFixed(2))+'x';if(s.textContent!==v)s.textContent=v;}}\r\n"
     "(function frame(){draw2D();drawFront();syncPlay();requestAnimationFrame(frame);})();",
     'syncPlay'),
    # ⑥ 画布点击也走 togglePlay（原来直接翻 paused，按钮文字会失联）
    ("c2d.addEventListener('click',()=>{paused=!paused;if(!paused&&speed===0)"
     "{speed=0.5;document.getElementById('spd').textContent='0.5x';}});",
     "c2d.addEventListener('click',()=>{togglePlay();if(!paused&&speed===0){speed=0.5;}});",
     '画布点击'),
]


def main():
    dry = '--dry' in sys.argv
    b = open(P, 'rb').read()
    print('BEFORE %d B  md5 %s  CR %d' % (len(b), hashlib.md5(b).hexdigest()[:10], b.count(b'\r')))
    s = b.decode('utf-8')
    ok = True
    for old, new, tag in PAIRS:
        c = s.count(old)
        print('  [%s] count=%d %s' % (tag, c, 'OK' if c == 1 else '✗ ABORT'))
        if c != 1:
            ok = False
    if not ok or dry:
        print('DRY / ABORT —— 未写盘')
        return 1
    for old, new, tag in PAIRS:
        s = s.replace(old, new, 1)
    out = s.encode('utf-8')
    cr = b.count(b'\r')
    assert out.count(b'\r') == cr + 4, 'CRLF 数不对：%d -> %d' % (cr, out.count(b'\r'))
    f = open(P, 'r+b')
    f.seek(0); f.write(out); f.truncate(); f.close()
    nb = open(P, 'rb').read()
    print('AFTER  %d B  md5 %s  CR %d' % (len(nb), hashlib.md5(nb).hexdigest()[:10], nb.count(b'\r')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
