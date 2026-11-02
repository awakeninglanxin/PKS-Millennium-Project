# -*- coding: utf-8 -*-
"""_diag_orbit_anim.py —— 判定 seg_orbit_spin 两版的 canvas 是否真的在动（2026-11-02）"""
import json
import os
import sys
import time

from _shot_generic import serve, chrome
from _cdp import CDP

OUT = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_diag_orbit')
os.makedirs(OUT, exist_ok=True)

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/scripts_补充"

SAMPLER = r'''(()=>{
  function sig(id,n){
    const c=document.getElementById(id); if(!c) return null;
    const g=document.createElement('canvas'); g.width=n; g.height=n;
    g.getContext('2d').drawImage(c,0,0,n,n);
    const d=g.getContext('2d').getImageData(0,0,n,n).data;
    let h=0; for(let i=0;i<d.length;i+=97){ h=(h*31 + d[i])>>>0; }
    return h;
  }
  window.__sig = function(){ return {a:sig('c2d',64), b:sig('c3dv',64),
      angle:(typeof angle!=='undefined'?+angle.toFixed(4):null),
      yaw:(typeof viewYaw!=='undefined'?+viewYaw.toFixed(4):null),
      paused:(typeof paused!=='undefined'?paused:null)}; };
  const o={};
  for(const id of ['c2d','c3dv']){ const c=document.getElementById(id);
    if(c){const r=c.getBoundingClientRect(); o[id]=[Math.round(r.top+scrollY),Math.round(r.height),Math.round(r.width)];} }
  o.h=document.body.scrollHeight;
  return JSON.stringify(o);
})()'''


def run(page, tag):
    httpd, port = serve(ROOT)
    url = 'http://127.0.0.1:%d/%s' % (port, page)
    proc, ws = chrome(url, 1500, 980)
    if not ws:
        print('NO CDP'); return
    c = CDP(ws)
    c.send('Runtime.enable'); c.send('Page.enable')
    time.sleep(2.6)
    print('==', page)
    print('  canvas', c.ev(SAMPLER))
    c.ev('window.__sig()')
    s1 = c.ev('JSON.stringify(window.__sig())')
    time.sleep(1.2)
    s2 = c.ev('JSON.stringify(window.__sig())')
    print('  t0', s1)
    print('  t1', s2)
    d1, d2 = json.loads(s1 or '{}'), json.loads(s2 or '{}')
    for k in ('a', 'b', 'angle', 'yaw', 'paused'):
        same = d1.get(k) == d2.get(k)
        print('   %-7s same=%s  %s -> %s' % (k, same, d1.get(k), d2.get(k)))
    # 裁 c3dv 并滚动
    box = json.loads(c.ev(SAMPLER) or '{}')
    if 'c3dv' in box:
        top, hh, ww = box['c3dv']
        c.ev('scrollTo(0,%d)' % max(0, top - 20))
        time.sleep(0.6)
        c.shot(os.path.join(OUT, tag + '_c3dv.png'), {'x': 0, 'y': 0, 'width': 1500, 'height': min(700, 980)})
    if 'c2d' in box:
        top, hh, ww = box['c2d']
        c.ev('scrollTo(0,%d)' % max(0, top - 20))
        time.sleep(0.6)
        c.shot(os.path.join(OUT, tag + '_c2d.png'), {'x': 0, 'y': 0, 'width': 1500, 'height': min(700, 980)})
    c.close(); proc.kill(); httpd.shutdown()


if __name__ == '__main__':
    for pg, tg in [('seg_orbit_spin.html', 'new'), ('seg_orbit_spin原版.html', 'org')]:
        run(pg, tg)
