# -*- coding: utf-8 -*-
"""_probe_v9_energy.py —— 专测 Ⅷ 页（v9）新增的第六节「能量账」与 ④ 闸门

为什么单独写（2026-11-01）：
    probe_koilon_app.py 的 finish() 只量「最后停留的那个视图」，其余 section 是 display:none、
    尺寸全 0，被 r.width===0 跳过 ⟹ 新章节从来没被单独量过。上一版就栽在这：
    整张卡片插到 </section> 外面，111 项仍全绿。所以新内容必须自带一段独立测量。

测六件事：
    ① 六节内容与 ④ 闸门卡真的落在 section#v9 内部（不是掉到 </section> 之后）
    ② 闸门从 3 张变 4 张
    ③ 交互 SVG 两根柱子首帧有高度、净输出读数恒为 0
    ④ 拖 R 到 0.001：环流柱与源付出柱同步变高，净输出**仍是 0**（这是本节的核心断言）
    ⑤ 758 / 820 / 1000 / 1300 四档：正文右缘 ≤ 面板左缘（不是「越界 0」那种假绿）
    ⑥ SVG 内文字不被 viewBox 裁掉（rect 量不出「被切掉」）

用法：py -3.12 scripts_补充/_probe_v9_energy.py [宽度...]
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
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cdp import CDP as _CDP  # noqa: E402

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
SRC = os.path.join(ROOT, 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
TMP = r"C:/tmp/_probe_v9"
os.makedirs(TMP, exist_ok=True)
COPY = os.path.join(ROOT, '_probe_v9_tmp.html')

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

  /* 2026-11-02 补：任何 iframe 一 load 就立刻把内嵌页的动画停掉（paused=true）。
     原因：蛋外鞘页自 v9.40 起默认 paused=false，一加载就跑 300 粒子 rAF；
     headless 软渲染下每帧极慢 ⟹ 渲染进程永远不 idle ⟹ --dump-dom 等不到 load，
     实测墙钟 >240 s 直接 TimeoutExpired。iframe 同源（同一个 http server），可直接进 contentWindow。
     只停动画、不改布局：section#v9 的尺寸测量不依赖内嵌页是否在动。 */
  document.addEventListener('load', function(e){
    var t = e.target;
    if(t && t.tagName === 'IFRAME'){
      try{ t.contentWindow.paused = true; }catch(err){}
    }
  }, true);

  step(1500, function(){
    var nav = [].slice.call(document.querySelectorAll('nav.tabs button'));
    var btn = nav.filter(function(b){ return b.getAttribute('data-v') === 'v9'; })[0];
    if(btn) btn.click();

    step(800, function(){
      var sec = document.getElementById('v9');
      t('section#v9 存在', !!sec);
      if(!sec){ finish(); return; }
      var body = txt(sec);

      /* ① 内容真的在 section 内 */
      t('六节标题在 section 内', body.indexOf('六、能量账') >= 0, body.length);
      t('含「净输出 = 流入」账本', body.indexOf('净输出 = 流入') >= 0);
      t('含超导持续电流锚点', body.indexOf('超导') >= 0);
      t('含 P_out <= eta S A', body.indexOf('S · A') >= 0);
      t('含 18 km 算账', body.indexOf('18 km') >= 0);
      t('含 0 = ∞ 的数学边界', body.indexOf('0 = ∞') >= 0);
      t('六-5 Bashar 段存在', body.indexOf('Bashar') >= 0);
      t('含 Wheeler 单电子宇宙', body.indexOf('单电子宇宙') >= 0);
      t('含宇宙常数观测值 5.7e-10', body.indexOf('5.7×10⁻¹⁰') >= 0);
      /* ── v2.7 新增六-6 / 六-7 / 六-8 ── */
      t('六-6 无限频率段存在', body.indexOf('振动频率是无限的') >= 0);
      t('含三种落法互斥穷尽', body.indexOf('互斥且穷尽') >= 0);
      t('含固定能量下 v_max 不变（数值逐位）', body.indexOf('1.414213562373') >= 0);
      t('含零点能 Casimir 1.3007 mPa', body.indexOf('1.3007 mPa') >= 0);
      t('六-7 同频同模式段存在', body.indexOf('同频同模式') >= 0);
      t('含 Kapitza 摆实测', body.indexOf('Kapitza') >= 0);
      t('含有效势上限 1/2', body.indexOf('0.500000') >= 0);
      t('六-8 三句名言段存在', body.indexOf('现象在于运动') >= 0);
      t('含「源泉是库不是源」', body.indexOf('能量库') >= 0);
      t('含裁决「规范冗余」', body.indexOf('规范冗余') >= 0);
      t('无 __ROWS__ 残留', body.indexOf('__ROWS__') < 0);
      t('无 __LINE__ 残留', body.indexOf('__LINE__') < 0);

      /* ② 闸门 3 → 4 */
      /* Ⅷ 页有两处 .chain（闸门一处在二节，另一处在别处），必须按内容选那一个 */
      var gateCh = [].slice.call(sec.querySelectorAll('.chain')).filter(function(c){
        return (c.textContent || '').indexOf('越界 = 0') >= 0;
      })[0];
      t('闸门 chain 存在', !!gateCh);
      var steps = gateCh ? gateCh.querySelectorAll('.step').length : -1;
      t('闸门卡 = 4 张', steps === 4, steps);
      t('第 ④ 卡写明「能量账」', body.indexOf('能量账（本页补的）') >= 0);
      t('二节标题已改「四个」', body.indexOf('四个自检闸门') >= 0);

      /* ③ 交互首帧 */
      var sv = document.getElementById('enSvg');
      t('能量账 SVG 存在', !!sv);
      var b1 = document.getElementById('enB1'), b2 = document.getElementById('enB2');
      var h1 = b1 ? parseFloat(b1.getAttribute('height')) : -1;
      var h2 = b2 ? parseFloat(b2.getAttribute('height')) : -1;
      t('环流柱首帧有高度', h1 > 2, h1);
      t('源付出柱首帧有高度', h2 > 2, h2);
      var z = txt(document.getElementById('enT0'));
      t('净输出标注为 0', z.trim() === '0', z);
      var q0 = txt(document.getElementById('enQ')), u0 = txt(document.getElementById('enU'));
      t('Q 读数非空且非 NaN', q0.length > 0 && q0.indexOf('NaN') < 0, q0);
      t('U 读数非空且非 NaN', u0.length > 0 && u0.indexOf('NaN') < 0, u0);
      R.init = {h1: h1, h2: h2, Q: q0, U: u0, notes: z};

      /* ④ 拖 R 到 0.001（耗散降三个量级） */
      var s = document.getElementById('enR');
      t('R 滑杆存在', !!s);
      if(s){
        s.value = '-3';
        s.dispatchEvent(new Event('input', {bubbles: true}));
      }
      var H1 = b1 ? parseFloat(b1.getAttribute('height')) : -1;
      var H2 = b2 ? parseFloat(b2.getAttribute('height')) : -1;
      t('拖 R 后环流柱变高', H1 > h1 * 1.5, [h1, H1]);
      t('拖 R 后源付出柱变高', H2 > h2 * 1.5, [h2, H2]);
      t('环流柱未冲出画布', H1 <= 234.5, H1);
      t('净输出仍标 0（核心断言）', txt(document.getElementById('enT0')).trim() === '0');
      var q1 = txt(document.getElementById('enQ')), p1 = txt(document.getElementById('enP'));
      t('Q 读数已更新', q1 !== q0, [q0, q1]);
      t('P_in 读数非 NaN', p1.indexOf('NaN') < 0 && p1.length > 0, p1);
      R.after = {h1: H1, h2: H2, Q: q1, Pin: p1};

      /* ⑤ 布局：正文右缘 vs 面板左缘 */
      var dock = document.getElementById('dock');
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
                  who: String(worst.who).slice(0, 44), collapsed: collapsed,
                  bodyScroll: document.body.scrollWidth};
      t('正文右缘 ≤ 视口', worst.r <= vw + 1, R.layout);
      if(dockL !== null){
        t('正文右缘 ≤ 面板左缘', worst.r <= dockL + 1, R.layout);
      }
      t('body 无横向溢出', document.body.scrollWidth <= vw + 1, R.layout);

      var wide = [];
      [].slice.call(sec.querySelectorAll('table.spec')).forEach(function(tb, i){
        var r = tb.getBoundingClientRect();
        if(r.right > vw + 1) wide.push(i + ':' + Math.round(r.right));
      });
      t('表都不出视口', wide.length === 0, wide);

      /* ⑥ SVG 内文字不被裁 */
      var bad = [];
      if(sv){
        var r0 = sv.getBoundingClientRect();
        [].slice.call(sv.querySelectorAll('text')).forEach(function(tx){
          var r = tx.getBoundingClientRect();
          if(r.right > r0.right + 1 || r.left < r0.left - 1) bad.push((tx.textContent || '').slice(0, 14));
        });
      }
      t('SVG 内文字不被裁', bad.length === 0, bad);

      finish();
    });
  });

  function finish(){
    var o = document.getElementById('__out');
    if(o) o.textContent = 'RESULT::' + JSON.stringify(R);
    /* 2026-11-02 补：量完就把内嵌页的动画停掉。
       否则 --dump-dom 要等 --virtual-time-budget 耗尽，而 iframe 里蛋外鞘页
       （v9.40 起 paused=false，一加载就跑 300 粒子的 rAF）会把 9000ms 虚拟时间
       按 60fps 展开成几百帧重绘 ⟹ 实测墙钟 >180 s 直接 TimeoutExpired。
       停动画只是为了「量完能退场」，所有测量都在这行之前完成，不影响读数。 */
    try{
      var frs=[].slice.call(document.querySelectorAll('iframe'));
      frs.forEach(function(f){ try{ f.contentWindow.paused = true; }catch(e){} });
    }catch(e){}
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


def _ws_url(port, tries=120):
    """等 Chrome 起来并返回 page 目标的 ws 地址。"""
    for _ in range(tries):
        try:
            raw = urllib.request.urlopen('http://127.0.0.1:%d/json/list' % port, timeout=1).read()
            for t in json.loads(raw):
                if t.get('type') == 'page' and t.get('url', '') != 'about:blank':
                    return t['webSocketDebuggerUrl']
        except Exception:
            pass
        time.sleep(0.25)
    return None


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
    url = 'http://127.0.0.1:%d/_probe_v9_tmp.html' % port
    prof = os.path.join(TMP, 'prof%d' % width)
    cdpp = free_port()
    # 2026-11-02 改：不再用 --dump-dom。
    # 原写法 `--dump-dom --virtual-time-budget=N` 在本机 Chrome 上「永远等不到 load」：
    # Ⅷ 页内嵌蛋外鞘 iframe（v9.40 起默认 paused=false，300 粒子 rAF），headless 软渲染下
    # 渲染进程不 idle ⟹ 实测 1300 / 758 两档都 >240 s 直接 TimeoutExpired（4 分钟白等两轮）。
    # 改为 CDP：页面照常跑，脚本自己轮询 <pre id="__out">，读到 RESULT:: 就收工，不依赖 load 事件。
    proc = subprocess.Popen(
        [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
         '--no-default-browser-check', '--hide-scrollbars',
         '--remote-debugging-port=%d' % cdpp,
         '--user-data-dir=' + prof, '--window-size=%d,1400' % width, url],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    c = None
    try:
        ws = _ws_url(cdpp)
        if not ws:
            return None, 'no cdp'
        c = _CDP(ws)
        out = ''
        for _ in range(240):                     # 最长 120 s
            try:
                out = c.ev("(function(){var o=document.getElementById('__out');"
                           "return o?o.textContent:'';})()") or ''
            except Exception:
                out = ''
            if 'RESULT::' in out:
                break
            time.sleep(0.5)
    finally:
        try:
            if c:
                try:
                    c.call('Browser.close', {})
                except Exception:
                    pass
                c.close()
        except Exception:
            pass
        try:
            proc.terminate()
        except Exception:
            pass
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
        print('   首帧 %s' % json.dumps(R.get('init') or {}, ensure_ascii=False))
        print('   拖R后 %s' % json.dumps(R.get('after') or {}, ensure_ascii=False))
    print('\n==== %d OK / %d FAIL ====' % (ok, fail))
    try:
        os.remove(COPY)
    except Exception:
        pass
    return 0 if fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
