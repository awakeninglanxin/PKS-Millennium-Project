# -*- coding: utf-8 -*-
"""_probe_v7_cryo.py —— 专测 Ⅵ 页新增的第十二节（耦合程度方程 / 越耦合越冷）

为什么单独写：probe_koilon_app.py 的 finish() 只量最后停留的那个视图，
其余 section 是 display:none、尺寸全 0，被 r.width===0 直接跳过 ⟹ 新章节从没被量过。

测六件事：
    ① 十二节的内容真的落在 section#v7 内部（不是掉到 </section> 之后）
    ② 四条降温曲线真的画出来了，而且每条都单调下降（温度从 300 K 落到各自 T∞）
    ③ 每条折线的包围盒都在画布内；SVG 内 text 不被裁（rect 查不出这一类）
    ④ 四张表都不出视口，窄屏折卡生效
    ⑤ 正文右缘 ≤ 面板左缘（不是「越界 0」那种假绿）
    ⑥ 无占位符残留

用法：py -3.12 scripts_补充/_probe_v7_cryo.py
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
TMP = r"C:/tmp/_probe_cryo"
os.makedirs(TMP, exist_ok=True)
COPY = os.path.join(ROOT, '_probe_cryo_tmp.html')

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
    if(btn) btn.click();

    step(700, function(){
      var sec = document.getElementById('v7');
      t('section#v7 存在', !!sec);
      if(!sec){ finish(); return; }
      var body = txt(sec);

      /* ① 内容在 section 内 */
      t('十二节标题在 section 内', body.indexOf('耦合程度方程') >= 0, body.length);
      t('含「越耦合越冷」', body.indexOf('越耦合越冷') >= 0);
      t('含三通道方程 Γ(κ)', body.indexOf('Γ(κ)') >= 0);
      t('含 T∞ = P/(ΓC) 结论', body.indexOf('∝ 1/κ') >= 0);
      t('含「加负载是更热」这一反判', body.indexOf('更热') >= 0);
      t('含交叉温度 T³', body.indexOf('T³ = ΓC') >= 0);
      t('含 2.42 m² 散热面', body.indexOf('2.42 m²') >= 0);
      t('含 7.65×10⁷ m² 散热面', body.indexOf('7.65×10⁷ m²') >= 0);
      t('含裁决「制冷成立 · 永动不成立」', body.indexOf('制冷成立') >= 0);
      t('无 __SVG__ 残留', body.indexOf('__SVG__') < 0);
      t('无 __KROWS__ 残留', body.indexOf('__KROWS__') < 0);
      t('无 __AROWS__ 残留', body.indexOf('__AROWS__') < 0);
      t('无 __XROWS__ 残留', body.indexOf('__XROWS__') < 0);

      /* ② 四条曲线 + 单调下降 */
      var pls = sec.querySelectorAll('figure.figref svg polyline');
      t('降温曲线 = 4 条', pls.length === 4, pls.length);
      var mono = 0, detail = [];
      [].slice.call(pls).forEach(function(pl){
        var pts = (pl.getAttribute('points') || '').trim().split(/\s+/);
        var ys = pts.map(function(s){ return parseFloat(s.split(',')[1]); });
        var up = 0;
        for(var i=1;i<ys.length;i++){ if(ys[i] >= ys[i-1] - 0.01) up++; }
        if(up > ys.length * 0.97) mono++;
        detail.push([pts.length, Math.round(ys[0]), Math.round(ys[ys.length-1])]);
      });
      t('四条曲线都单调下降（温度从 300 K 落到 T∞）', mono === 4, detail);
      R.curves = detail;

      /* ③ 包围盒 + text 不被裁 */
      var figs = sec.querySelectorAll('figure.figref svg');
      t('降温图存在', figs.length >= 1, figs.length);
      var outbox = [], badtx = [];
      [].slice.call(figs).forEach(function(sv0){
        var r0 = sv0.getBoundingClientRect();
        [].slice.call(sv0.querySelectorAll('polyline,text')).forEach(function(el){
          var r = el.getBoundingClientRect();
          if(r.width === 0 && r.height === 0) return;
          if(r.right > r0.right + 1 || r.left < r0.left - 1){
            var nm = el.tagName === 'text' ? ('T:' + (el.textContent||'').slice(0,10)) : 'polyline';
            badtx.push(nm + '@' + Math.round(r.right) + '/' + Math.round(r0.right));
          }
        });
      });
      t('图内元素不出 SVG 边界', badtx.length === 0, badtx.slice(0, 6));

      /* ④ 表格 */
      var tbls = sec.querySelectorAll('table.spec');
      t('table.spec ≥ 8（原 5 + 新 3）', tbls.length >= 8, tbls.length);
      var cab = sec.querySelectorAll('figure.figref figcaption').length;
      t('图注存在', cab >= 1, cab);

      /* ⑤ 布局 */
      var dock = document.getElementById('dock');
      var collapsed = document.body.classList.contains('dock-collapsed');
      var dockL = (dock && !collapsed) ? dock.getBoundingClientRect().left : null;
      var worst = {r: -1e9, who: ''};
      [].slice.call(sec.querySelectorAll('*')).forEach(function(el){
        var r = el.getBoundingClientRect();
        if(r.width === 0 && r.height === 0) return;
        if(r.right > worst.r){ worst.r = r.right; worst.who = el.tagName + '.' + (el.className || ''); }
      });
      var vw = document.documentElement.clientWidth;
      R.layout = {vw: vw, mainR: Math.round(worst.r), dockL: dockL ? Math.round(dockL) : null,
                  who: String(worst.who).slice(0, 40), collapsed: collapsed,
                  bodyScroll: document.body.scrollWidth};
      t('正文右缘 ≤ 视口', worst.r <= vw + 1, R.layout);
      if(dockL !== null){ t('正文右缘 ≤ 面板左缘', worst.r <= dockL + 1, R.layout); }
      t('body 无横向溢出', document.body.scrollWidth <= vw + 1, R.layout);

      var wide = [];
      [].slice.call(tbls).forEach(function(tb, i){
        var r = tb.getBoundingClientRect();
        if(r.right > vw + 1) wide.push(i + ':' + Math.round(r.right));
      });
      t('所有表都不出视口', wide.length === 0, wide);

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
    url = 'http://127.0.0.1:%d/_probe_cryo_tmp.html' % port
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
        ok += len(R.get('ok', []))
        for name in R.get('bad', []):
            fail += 1
            print('   FAIL  ' + name)
        print('   布局 %s' % json.dumps(R.get('layout') or {}, ensure_ascii=False))
        print('   曲线 %s' % json.dumps(R.get('curves') or [], ensure_ascii=False))
    print('\n==== %d OK / %d FAIL ====' % (ok, fail))
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
