# -*- coding: utf-8 -*-
"""_probe_v7_selflock.py —— 专测 Ⅵ 页新增的第十一节（自锁相 / 闭合轨迹）

为什么单独写（2026-11-01）：
    probe_koilon_app.py 的 finish() 只量「最后停留的那个视图」，其余 section 是 display:none、尺寸全 0，
    被 r.width===0 直接跳过 ⟹ 新加的章节从来没被单独量过。2026-10-30 就栽过：
    整张卡片插到 </section> 外面，111 项仍全绿。所以新页必须自带一段独立测量。

测五件事：
    ① 十一节的 6 张卡真的落在 section#v7 内部（不是掉到 </section> 之后）
    ② 交互 SVG 的首帧真的画出了路径（点数、包围盒都在合理范围）
    ③ 拖 K 越过阈值后，路径/判定/残差三处同步变化（锁定 ⟺ 路径不再糊成环带）
    ④ 758 / 820 / 1000 / 1300 四档：正文右缘 ≤ 面板左缘（不是「越界 0」那种假绿）
    ⑤ 无 body 横向溢出

用法：py -3.12 scripts_补充/_probe_v7_selflock.py
"""
import functools
import http.server
import io
import json
import os
import re
import socket
import socketserver
import subprocess
import sys
import threading
import time

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
SRC = os.path.join(ROOT, 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
TMP = r"C:/tmp/_probe_v7"
os.makedirs(TMP, exist_ok=True)
COPY = os.path.join(ROOT, '_probe_v7_tmp.html')

INJECT = r"""
<pre id="__out" style="display:none"></pre>
<script>
(function(){
  function step(ms, fn){ setTimeout(fn, ms); }
  var R = {ok:[], bad:[]};
  function t(name, cond, extra){
    if(cond) R.ok.push(name);
    else R.bad.push(name + ' :: ' + JSON.stringify(extra === undefined ? null : extra));
  }
  function txt(el){ return el ? (el.textContent || '') : ''; }

  step(1500, function(){
    var nav = [].slice.call(document.querySelectorAll('nav.tabs button'));
    var btn = nav.filter(function(b){ return b.getAttribute('data-v') === 'v7'; })[0];
    if(!btn){ btn = nav[6]; }
    if(btn) btn.click();

    step(700, function(){
      var sec = document.getElementById('v7');
      t('section#v7 存在', !!sec);
      if(!sec){ R.done = 1; finish(); return; }
      var body = txt(sec);

      /* ① 内容真的在 section 内 */
      t('十一节标题在 section 内', body.indexOf('把 φ_n 换成变量') >= 0, body.length);
      t('含「自锁相」字样', body.indexOf('自锁相') >= 0);
      t('含 Arnold 舌说明', body.indexOf('Arnold 舌') >= 0);
      t('含 K/N 带宽判据', body.indexOf('K / N') >= 0);
      var cards = sec.querySelectorAll('.card').length;
      t('卡片数 ≥ 12（原 7 + 新 6）', cards >= 12, cards);
      var tbls = sec.querySelectorAll('table.spec').length;
      t('table.spec 数 ≥ 5（原 3 + 新 2）', tbls >= 5, tbls);

      /* 数值表里的行是不是真的填了（不是 __ROWS__ 残留） */
      t('无 __ROWS__ 残留', body.indexOf('__ROWS__') < 0);
      t('无 __TONGUE__ 残留', body.indexOf('__TONGUE__') < 0);
      t('无 __E1680__ 残留', body.indexOf('__E1680__') < 0);
      t('ε 边界值 0.000595 出现', body.indexOf('0.000595') >= 0);

      /* ② 交互 SVG 首帧 */
      var sv = document.getElementById('slkSvg');
      t('交互 SVG 存在', !!sv);
      var p = sv && sv.querySelector('path');
      var d0 = p ? (p.getAttribute('d') || '') : '';
      var np0 = (d0.match(/[ML]/g) || []).length;
      t('路径已画出（点 ≥ 400）', np0 >= 400, np0);
      var bb = p ? p.getBBox() : null;
      t('路径包围盒在画布内', !!bb && bb.x > -60 && bb.y > -60 &&
        bb.x + bb.width < 360 && bb.y + bb.height < 360,
        bb ? [Math.round(bb.x), Math.round(bb.y), Math.round(bb.width), Math.round(bb.height)] : null);
      var lk0 = txt(document.getElementById('slkLk'));
      var res0 = txt(document.getElementById('slkRes'));
      t('初始判定=失锁（K=0.50 < Nε=0.80）', lk0.indexOf('失锁') >= 0, lk0);
      R.init = {n: np0, lock: lk0, res: res0, dlen: d0.length};

      /* ③ 拖 K 越过阈值 */
      var rk = document.getElementById('slkK');
      t('K 滑杆存在', !!rk);
      if(rk){
        rk.value = '1.20';
        rk.dispatchEvent(new Event('input', {bubbles: true}));
      }
      var d1 = p ? (p.getAttribute('d') || '') : '';
      var lk1 = txt(document.getElementById('slkLk'));
      var res1 = txt(document.getElementById('slkRes'));
      t('拖 K 后判定=锁定', lk1.indexOf('锁定') >= 0, lk1);
      t('拖 K 后路径变了', d1 !== d0, [d0.length, d1.length]);
      t('锁定后残差≈0', /机器零|^0/.test(res1) || parseFloat(res1) === 0, res1);
      t('失锁残差非零', !(parseFloat(res0) === 0), res0);
      R.after = {lock: lk1, res: res1, dlen: d1.length};

      /* 拖 N：瓣数跟着变 */
      var rn = document.getElementById('slkN');
      var d2 = d1;
      if(rn){
        rn.value = '7'; rn.dispatchEvent(new Event('input', {bubbles: true}));
        d2 = p ? (p.getAttribute('d') || '') : '';
      }
      t('拖 N 后路径再变', d2 !== d1, [d1.length, d2.length]);
      t('瓣数读数=7', txt(document.getElementById('slkPt')) === '7', txt(document.getElementById('slkPt')));

      /* ④ 布局：正文右缘 vs 面板左缘 */
      var dock = document.getElementById('dock');
      var main = document.querySelector('main') || sec;
      var collapsed = document.body.classList.contains('dock-collapsed');
      var dockL = (dock && !collapsed) ? dock.getBoundingClientRect().left : null;
      var worst = {r: 0, who: ''};
      [].slice.call(sec.querySelectorAll('*')).forEach(function(el){
        var r = el.getBoundingClientRect();
        if(r.width === 0 && r.height === 0) return;
        if(r.right > worst.r){ worst.r = r.right; worst.who = el.tagName + '.' + (el.className || ''); }
      });
      var vw = document.documentElement.clientWidth;
      R.layout = {vw: vw, mainR: Math.round(worst.r), dockL: dockL ? Math.round(dockL) : null,
                  who: String(worst.who).slice(0, 40), collapsed: collapsed,
                  bodyScroll: document.body.scrollWidth, clientW: document.documentElement.clientWidth};
      t('正文右缘 ≤ 视口', worst.r <= vw + 1, R.layout);
      if(dockL !== null){
        t('正文右缘 ≤ 面板左缘', worst.r <= dockL + 1, R.layout);
      }
      t('body 无横向溢出', document.body.scrollWidth <= vw + 1, R.layout);

      /* ⑤ 表格在窄屏是否折成卡片（不该横向溢出） */
      var t7 = sec.querySelectorAll('table.spec');
      var wide = [];
      [].slice.call(t7).forEach(function(tb, i){
        var r = tb.getBoundingClientRect();
        if(r.right > vw + 1) wide.push(i + ':' + Math.round(r.right));
      });
      t('6 张表都不出视口', wide.length === 0, wide);

      /* ⑥ SVG 根元素默认 overflow:hidden ⟹ 图内文字超出 viewBox 会被直接切掉，
            而 getBoundingClientRect 仍报未裁的几何。必须单独查一遍。 */
      var figs = sec.querySelectorAll('figure.figref svg');
      t('Arnold 舌图存在', figs.length >= 1, figs.length);
      var badtx = [];
      [].slice.call(figs).forEach(function(sv0){
        var r0 = sv0.getBoundingClientRect();
        [].slice.call(sv0.querySelectorAll('text')).forEach(function(tx){
          var r = tx.getBoundingClientRect();
          if(r.right > r0.right + 1) badtx.push((tx.textContent || '').slice(0, 12));
        });
      });
      t('图内文字不被 SVG 裁掉', badtx.length === 0, badtx);

      finish();
    });
  });

  function finish(){
    var o = document.getElementById('__out');
    if(o) o.textContent = 'RESULT::' + JSON.stringify(R);
  }
})();
</script>
"""


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def run_one(width):
    html = io.open(SRC, encoding='utf-8').read()
    assert html.count('</body>') == 1
    io.open(COPY, 'w', encoding='utf-8', newline='\n').write(
        html.replace('</body>', INJECT + '</body>'))

    port = free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    url = 'http://127.0.0.1:%d/_probe_v7_tmp.html' % port
    prof = os.path.join(TMP, 'prof%d' % width)
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
           '--user-data-dir=' + prof, '--virtual-time-budget=9000',
           '--window-size=%d,1400' % width, '--dump-dom', url]
    try:
        out = subprocess.run(cmd, capture_output=True, timeout=180).stdout.decode('utf-8', 'replace')
    finally:
        httpd.shutdown()
    m = re.search(r'RESULT::(\{.*?\})</pre>', out, re.S)
    if not m:
        m = re.search(r'RESULT::(\{.*)', out, re.S)
    if not m:
        return None, out
    raw = m.group(1)
    # JSON 里可能有裸的 < > 被 HTML 转义
    raw = raw.replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    try:
        return json.loads(raw), out
    except Exception as e:
        return None, 'JSON parse fail %s :: %s' % (e, raw[:400])


def main():
    widths = [int(x) for x in sys.argv[1:]] or [1300, 1000, 820, 758]
    ok = fail = 0
    for w in widths:
        R, raw = run_one(w)
        print('=== 宽度 %d ===' % w)
        if R is None:
            print('   读不到结果：', str(raw)[:400])
            fail += 1
            continue
        for name in R.get('ok', []):
            ok += 1
        for name in R.get('bad', []):
            fail += 1
            print('   FAIL  ' + name)
        lay = R.get('layout') or {}
        print('   布局 %s' % json.dumps(lay, ensure_ascii=False))
        print('   首帧 %s' % json.dumps(R.get('init') or {}, ensure_ascii=False))
        print('   拖K后 %s' % json.dumps(R.get('after') or {}, ensure_ascii=False))
    print('\n==== %d OK / %d FAIL ====' % (ok, fail))
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
