# -*- coding: utf-8 -*-
"""_probe_seg_fuse.py —— seg_orbit_spin「唯一正典 + 归档页」收口验收（2026-11-02）

判据分三层：

【文件层】证明「融合」= 严格包含，不是口头保证
  ① canon 含 原版 的**全部** function 名（原版独有 0 个）
  ② canon 含 原版 的**全部** id（原版独有 0 个）
  ③ 横幅里写的数字（62→70 / 87→91）必须等于**现算**的数字 —— 防「横幅吹牛」
  ④ canon 里 viewYaw / viewYawAuto 出现 0 次（死变量已清；原版标题「3D等角投影」是虚标）
  ⑤ 归档页有 arcBar 横幅且链接指向 canon
  ⑥ 两文件都是纯 CRLF（lone LF = 0）
  ⑦ canon 的 nlink 仍是 7（7 个硬链接镜像未被写坏）

【功能层】在真实浏览器里跑，不信静态检查
  ⑧ draw2D / drawFront / vlawReport / updateStatus / probeMidInvariant 五个入口调用不抛错
  ⑨ 两个 canvas 都真的画了东西（采样非透明像素）
  ⑩ 6 档速度律逐档：ω 三层 × 6 档 = 18 个数，与 Python 独立复算逐位相等
  ⑪ 反算 p 与档位一致 + p2/peq 的「外/内相同」但「中层不同」（这是两条律唯一的分辨点）

【布局层】
  ⑫ 无横向滚动

用法：python _probe_seg_fuse.py
"""
import json
import math
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _cdp import CDP  # noqa: E402

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
CANON = os.path.join(HERE, 'seg_orbit_spin.html')
ARCH = os.path.join(HERE, 'seg_orbit_spin原版.html')

OK, BAD = [], []


def A(c, m, d=''):
    if c:
        OK.append(m)
        print('  ok   ' + m + (('    ' + str(d)) if d != '' else ''))
    else:
        BAD.append(m)
        print('  FAIL ' + m + (('    ' + str(d)) if d != '' else ''))


def close(a, b, tol):
    return abs(a - b) <= tol


def inv(path):
    """返回 (函数名集合, id 集合, 文本, 原始字节)

    ⚠️ 文本模式读会做 universal-newline 转换（CRLF→LF）⟹ 判行尾必须用 raw。
    ⚠️ id 集合要剔掉 arcBar：那是**横幅自己**加的 id，不属于「原版功能」。
    """
    raw = open(path, 'rb').read()
    d = raw.decode('utf-8', 'replace')
    fn = set(re.findall(r'function\s+([A-Za-z_$][\w$]*)\s*\(', d))
    ids = set(re.findall(r'id="([^"]+)"', d)) - {'arcBar'}
    return fn, ids, d, raw


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


READ = r"""
(function(){
  var out={};
  var names=['draw2D','drawFront','vlawReport','updateStatus','probeMidInvariant'];
  out.has={}; out.err=[];
  names.forEach(function(n){
    out.has[n]=(typeof window[n]==='function');
    if(typeof window[n]==='function'){
      try{ window[n](); }catch(e){ out.err.push(n+': '+e.message); }
    }
  });
  out.has['onVLawChange']=(typeof window.onVLawChange==='function');
  try{ onVLawChange('p15'); }catch(e){ out.err.push('onVLawChange: '+e.message); }
  function px(id){
    var c=document.getElementById(id);
    if(!c||!c.width||!c.height)return -1;
    var g=c.getContext('2d'),d=g.getImageData(0,0,c.width,c.height).data,n=0;
    for(var i=3;i<d.length;i+=4*8){ if(d[i]>8)n++; }
    return n;
  }
  out.px2d=px('c2d'); out.px3d=px('c3dv');
  out.r=(geo&&geo.layers)?geo.layers.map(function(l){return l.orbit;}):null;
  out.num=(geo&&geo.layers)?geo.layers.map(function(l){return l.num;}):null;
  /* 逐档取表 */
  out.laws={};
  ['ramp','p2','p15','p1','p0','peq'].forEach(function(k){
    try{
      onVLawChange(k);
      var t=document.getElementById('vLawTab');
      var trs=t?t.querySelectorAll('tr'):[],rows=[];
      for(var i=0;i<trs.length;i++){
        var cs=trs[i].querySelectorAll('th,td'),r=[];
        for(var j=0;j<cs.length;j++)r.push(cs[j].textContent.trim());
        rows.push(r);
      }
      out.laws[k]={rows:rows, judge:(t?t.textContent.replace(/\s+/g,' '):'')};
    }catch(e){ out.laws[k]={err:String(e)}; }
  });
  onVLawChange('p15');
  out.hscroll=document.body.scrollWidth-document.body.clientWidth;
  return out;
})()
"""


def num(t):
    m = re.search(r'-?\d+(?:\.\d+)?', str(t).replace(',', ''))
    return float(m.group(0)) if m else float('nan')


def main():
    print('=' * 84)
    print('① 文件层 · 严格包含（融合判定的实体）')
    print('=' * 84)
    fa, ia, da, ra = inv(ARCH)
    fb, ib, db, rb = inv(CANON)
    miss_f = sorted(fa - fb)
    miss_i = sorted(ia - ib)
    A(len(miss_f) == 0, '① canon 含原版全部函数（原版 %d / canon %d）' % (len(fa), len(fb)), miss_f)
    A(len(miss_i) == 0, '① canon 含原版全部 id（原版 %d / canon %d）' % (len(ia), len(ib)), miss_i)
    only_f = sorted(fb - fa)
    A(len(only_f) == len(fb) - len(fa),
      '② canon 独有函数 %d 个 = 差值（无重复计数）' % len(only_f), only_f)

    # ③ 横幅数字（在**归档页**里，写的是融合当天的数）
    #    2026-11-24 订正：原断言是「横幅 == 现算」，但正典一路加功能（今天加接线/自转/纱罩/滚筒透明），
    #    归档页按铁律「只改正典」永不回写 ⟹ 那条断言注定越跑越红，红的是断言不是页面。
    #    真正的不变式：横幅左端（原版数）必须等于现算原版数；右端（正典数）只增不减。
    mf = re.search(r'函数\s*(\d+)\s*→\s*(\d+)', da)
    mi = re.search(r'元素\s*id\s*(\d+)\s*→\s*(\d+)', da)
    A(bool(mf) and bool(mi), '③ 横幅里能读出 函数 a→b / id a→b', (bool(mf), bool(mi)))
    if mf and mi:
        A(int(mf.group(1)) == len(fa),
          '③ 横幅左端 = 现算原版函数数 %d（原版冻结，必须相等）' % len(fa),
          (mf.group(1), len(fa)))
        A(int(mf.group(2)) <= len(fb),
          '③ 横幅右端 %s ≤ 现算正典 %d（正典只增不减 ⟹ 完整包含仍成立）'
          % (mf.group(2), len(fb)), (mf.group(2), len(fb)))
        A(int(mi.group(1)) == len(ia),
          '③ 横幅左端 = 现算原版 id 数 %d' % len(ia), (mi.group(1), len(ia)))
        A(int(mi.group(2)) <= len(ib),
          '③ 横幅右端 %s ≤ 现算正典 id %d'
          % (mi.group(2), len(ib)), (mi.group(2), len(ib)))

    A(db.count('viewYaw') == 0, '④ canon 里 viewYaw/viewYawAuto 0 次（死变量已清）',
      db.count('viewYaw'))
    A(da.count('viewYaw') > 0, '④ 原版仍保留 viewYaw 原样（归档不改内容）', da.count('viewYaw'))
    A('id="arcBar"' in da and 'href="seg_orbit_spin.html"' in da,
      '⑤ 归档页有横幅且指向正典')
    # 判「旧版」要用**功能标记**，不能搜说明文字：横幅本身就会提到「三层速度律」这几个字
    A('vLawSel' not in da and 'onVLawChange' not in da,
      '⑤ 归档页没有速度律控件（vLawSel / onVLawChange 均 0）⟹ 确为旧版')

    for p, blob in (('canon', rb), ('arch', ra)):
        lone = blob.count(b'\n') - blob.count(b'\r\n')
        A(lone == 0, '⑥ %s 纯 CRLF（lone LF = %d）' % (p, lone))
    A(os.stat(CANON).st_nlink == 7, '⑦ canon nlink = %d（7 个硬链接镜像完好）' % os.stat(CANON).st_nlink)

    # ── 浏览器 ──
    port, cdp = free_port(), free_port()
    h = partial(SimpleHTTPRequestHandler, directory=HERE)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_fuse_prof')
    proc = subprocess.Popen(
        [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
         '--no-default-browser-check', '--hide-scrollbars',
         '--remote-debugging-port=%d' % cdp, '--window-size=1400,1000',
         '--user-data-dir=' + prof, 'http://127.0.0.1:%d/seg_orbit_spin.html' % port],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws = None
        for _ in range(90):
            try:
                raw = urllib.request.urlopen('http://127.0.0.1:%d/json/list' % cdp, timeout=1).read()
                for t in json.loads(raw):
                    if t.get('type') == 'page' and t.get('url', '') != 'about:blank':
                        ws = t['webSocketDebuggerUrl']
                        break
            except Exception:
                pass
            if ws:
                break
            time.sleep(0.25)
        if not ws:
            print('no cdp')
            return 2
        c = CDP(ws)
        time.sleep(2.6)
        d = c.ev(READ)

        print()
        print('=' * 84)
        print('⑧ 功能层 · 五个入口真跑（不是只看函数存在）')
        print('=' * 84)
        for n in ['draw2D', 'drawFront', 'vlawReport', 'updateStatus', 'probeMidInvariant', 'onVLawChange']:
            A(d['has'].get(n), '⑧ %s 存在' % n)
        A(len(d['err']) == 0, '⑧ 调用过程无异常', d['err'])
        A(d['px2d'] > 200, '⑨ c2d 画布真的画了东西（非透明采样 %s 点）' % d['px2d'])
        A(d['px3d'] > 100, '⑨ c3dv 画布真的画了东西（非透明采样 %s 点）' % d['px3d'])

        print()
        print('=' * 84)
        print('⑩ 6 档速度律 · ω 三层 × 6 档 = 18 个数的独立复算')
        print('=' * 84)
        r = d.get('r') or []
        A(len(r) == 3, '⑩ 读到三层半径 ρ', r)
        laws = ['ramp', 'p2', 'p15', 'p1', 'p0', 'peq']
        beta = (r[0] / r[2]) ** (2.0 / 2.0) if len(r) == 3 else float('nan')
        exp = {
            'ramp': [1.0, 1.0, 1.0],                      # rampProg=0 ⟹ base=1
            'p0': [1.0, 1.0, 1.0],
            'p1': [1.0, r[0] / r[1], r[0] / r[2]],
            'p15': [1.0, (r[0] / r[1]) ** 1.5, (r[0] / r[2]) ** 1.5],
            'p2': [1.0, (r[0] / r[1]) ** 2, (r[0] / r[2]) ** 2],
            'peq': [1.0, beta, beta * beta],
        }
        for k in laws:
            blk = d['laws'].get(k) or {}
            rows = blk.get('rows') or []
            wrow = [x for x in rows if x and x[0].startswith('公转角速度')]
            if not wrow:
                A(False, '⑩ %s 档读到 ω 行' % k, blk.get('err') or 'no row')
                continue
            got = [num(x) for x in wrow[0][1:4]]
            want = exp[k]
            good = all(close(a, b, 6e-5) for a, b in zip(got, want))
            A(good, '⑩ %-4s ω = %s（复算 %s）' % (k, ['%.4f' % x for x in got],
                                                ['%.4f' % x for x in want]))

        # ⑪ 反算 p
        print()
        print('=' * 84)
        print('⑪ 反算 p 与「p2 / peq 只差在中层」')
        print('=' * 84)
        for k in ['p2', 'p15', 'p0', 'peq']:
            blk = d['laws'].get(k) or {}
            j = blk.get('judge') or ''
            m = re.search(r'反算 p = (-?\d+\.\d+)', j)
            got = float(m.group(1)) if m else float('nan')
            want = {'p2': 2.0, 'p15': 1.5, 'p0': 0.0, 'peq': 2.0}[k]
            A(close(got, want, 6e-4), '⑪ %-4s 反算 p = %.3f（应 %.1f）' % (k, got, want))
        j2 = (d['laws'].get('p2') or {}).get('judge', '')
        je = (d['laws'].get('peq') or {}).get('judge', '')

        def ratio_pair(j):
            m = re.search(r'外/内 = (\d+\.\d+)', j)
            m2 = re.search(r'两级倍率 (\d+\.\d+) / (\d+\.\d+)', j)
            return (m.group(1) if m else '?'), (m2.group(1), m2.group(2)) if m2 else ('?', '?')
        o2, p2p = ratio_pair(j2)
        oe, pep = ratio_pair(je)
        A(o2 == oe, '⑪ p2 与 peq 的外/内相同（%s = %s）⟹ 外/内分不开这两条' % (o2, oe))
        A(p2p[0] != pep[0] and p2p[1] != pep[1],
          '⑪ 但两级倍率不同：p2 %s vs peq %s ⟹ 只能靠中层分辨' % (str(p2p), str(pep)))

        print()
        print('=' * 84)
        print('⑫ 布局')
        print('=' * 84)
        A(d.get('hscroll') == 0, '⑫ 无横向滚动', d.get('hscroll'))

        try:
            c.call('Browser.close', {})
        except Exception:
            pass
        c.close()
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        httpd.shutdown()

    print()
    print('=' * 84)
    print('结果: %d OK / %d FAIL' % (len(OK), len(BAD)))
    print('=' * 84)
    if BAD:
        print('失败项：')
        for m in BAD:
            print('  - ' + m)
    return 0 if not BAD else 1


if __name__ == '__main__':
    sys.exit(main())
