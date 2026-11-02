# -*- coding: utf-8 -*-
"""_diag_orbit_anim2.py —— 播放态 vs 暂停态对比 + 整页截图（2026-11-02）"""
import json
import os
import time

from _shot_generic import serve, chrome
from _cdp import CDP

OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_diag_orbit')
os.makedirs(OUT, exist_ok=True)
ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/scripts_补充"

SIG = r'''(()=>{function sig(id,n){const c=document.getElementById(id);if(!c)return null;
 const g=document.createElement('canvas');g.width=n;g.height=n;
 g.getContext('2d').drawImage(c,0,0,n,n);const d=g.getContext('2d').getImageData(0,0,n,n).data;
 let h=0;for(let i=0;i<d.length;i+=97)h=(h*31+d[i])>>>0;return h;}
 return JSON.stringify({a:sig('c2d',64),b:sig('c3dv',64),
  ang:+(typeof angle!=='undefined'?angle:0).toFixed(4),
  yaw:+(typeof viewYaw!=='undefined'?viewYaw:0).toFixed(4),
  paused:(typeof paused!=='undefined'?paused:null),
  speed:(typeof speed!=='undefined'?speed:null)});})()'''


def run(page, tag):
    httpd, port = serve(ROOT)
    url = 'http://127.0.0.1:%d/%s' % (port, page)
    proc, ws = chrome(url, 1400, 900)
    c = CDP(ws); c.send('Runtime.enable'); c.send('Page.enable')
    time.sleep(2.4)
    # 暂停态整页
    c.shot(os.path.join(OUT, tag + '_pause_full.png'), {'x': 0, 'y': 0, 'width': 1400, 'height': 2340})
    s0 = c.ev(SIG)
    # 点播放
    c.ev('paused=false; if(speed===0){speed=0.6;} 1')
    time.sleep(1.4)
    s1 = c.ev(SIG)
    c.shot(os.path.join(OUT, tag + '_play_full.png'), {'x': 0, 'y': 0, 'width': 1400, 'height': 2340})
    print('==', page)
    print('  pause', s0)
    print('  play1', s1)
    d0, d1 = json.loads(s0 or '{}'), json.loads(s1 or '{}')
    print('  c2d moved:', d0.get('a') != d1.get('a'), ' c3dv moved:', d0.get('b') != d1.get('b'))
    c.close(); proc.kill(); httpd.shutdown()


if __name__ == '__main__':
    for pg, tg in [('seg_orbit_spin.html', 'new'), ('seg_orbit_spin原版.html', 'org')]:
        run(pg, tg)
