# -*- coding: utf-8 -*-
"""
probe_koilon_app.py —— 《koilon 磁帆 × SEG 飞行原理 · 集成仿真台》验收探针

两种档位（靠 URL 上的 ?light=1 切换）：
  full  （1300 宽）   全量：页签、模块挂载与首帧、本体 iframe 帧内、面板、折叠、正文 token
  light （1000 / 758）只验布局与切换：先把三个 iframe 从 DOM 摘掉（不加载 1MB three.js），
                      再走一遍 11 个页签，量横向越界与 body 溢出 —— 窄屏最容易破的就是这个

⚠️ 四条踩过的坑，改这个脚本前先读：
  ① 必须走 HTTP：iframe 的 contentDocument 在 file:// 下跨源不可读；
  ② 记录动作要用普通 setTimeout，**不能**再 step() —— step 往队尾追加，嵌套会让所有
     「记录」跑到最后，读到的 act 全是最后一个页签；
  ③ 下一步的等待必须**长于**本步的记录延迟，否则下一步已经切走、本步才记录；
  ④ 模块首帧可能落在 rAF 里，虚拟时间下不保证被执行 ⟹ 采不到像素时先「推一下滑杆」
     逼它同步重画一次，再下结论。

用法：
  py -3.12 scripts_补充/probe_koilon_app.py
  py -3.12 scripts_补充/probe_koilon_app.py --keep
"""
import functools, http.server, io, json, os, re, socket, socketserver, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
APP = 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html'
SRC = os.path.join(ROOT, APP)
PROBE_COPY = os.path.join(ROOT, '_probe_koilon_tmp.html')
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
TMP = r'C:\tmp\_koilon_probe'
os.makedirs(TMP, exist_ok=True)

PROBE = r"""
<script>
window.__err = [];
window.addEventListener('error', function(e){ window.__err.push(String(e.message)); });
window.addEventListener('unhandledrejection', function(e){ window.__err.push('rej:' + e.reason); });

var LIGHT = /light/.test(location.search);
var OUT = {err: [], tabs: {}, px: {}, fr: {}, shover: {}};
function txt(el){ return el ? (el.textContent || '').replace(/[\s\u00a0]+/g, ' ').trim() : ''; }
function tab(v){ var b = document.querySelector('#tabs button[data-v="' + v + '"]'); if(b) b.click(); return !!b; }
function px(cv){
  if(!cv || !cv.width) return -1;
  try{
    var d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data, n = 0;
    for(var i = 3; i < d.length; i += 4){ if(d[i] !== 0) n++; }
    return n;
  }catch(e){ return -2; }        /* WebGL 画布 getContext('2d') 为 null ⟹ -2，属正常 */
}

var STEPS = [], iStep = 0;
function step(delay, fn){ STEPS.push([delay, fn]); }
function runNext(){
  if(iStep >= STEPS.length){ finish(); return; }
  var s = STEPS[iStep++];
  setTimeout(function(){ try{ s[1](); }catch(e){ OUT.err.push('step:' + e.message); } runNext(); }, s[0]);
}

function finish(){
  OUT.light = LIGHT ? 1 : 0;
  OUT.st2 = window.__KOILON_STATE();
  OUT.bodyW = document.body.scrollWidth;
  OUT.clientW = document.documentElement.clientWidth;
  OUT.over = 0; OUT.overList = [];
  var vw = document.documentElement.clientWidth;
  [].slice.call(document.querySelectorAll('body *')).forEach(function(el){
    if(el.tagName === 'IFRAME') return;              /* iframe 自身撑到 100%，不算越界 */
    var r = el.getBoundingClientRect();
    if(r.width === 0 && r.height === 0) return;
    if(r.right > vw + 1.5 || r.left < -1.5){
      var a = el.parentElement, sc = false;
      while(a && a !== document.body){
        var ox = getComputedStyle(a).overflowX;
        if(ox === 'auto' || ox === 'scroll'){ sc = true; break; }
        a = a.parentElement;
      }
      if(sc) return;
      OUT.over++;
      if(OUT.overList.length < 8){
        OUT.overList.push(el.tagName + '.' + (el.className || '') + ' r=' + Math.round(r.right));
      }
    }
  });
  /* 通用「被面板盖住」判据：正文最右边缘 ≤ dock 左边缘。
     🔴 right > vw 查不到这一类 —— 元素还在视口内，只是压在 fixed 的 #dock 底下。
        758 档曾经整条正文被压住 300px（innerWidth 736 / dock.left 401 / 正文右缘 705）。 */
  var dk = document.getElementById('dock');
  OUT.cover = {railL: Math.round(dk.getBoundingClientRect().left),
               dockW: Math.round(dk.getBoundingClientRect().width),
               collapsed: document.body.classList.contains('dock-collapsed') ? 1 : 0};
  var mr = 0, w0 = '';
  [].slice.call(document.querySelectorAll('main *')).forEach(function(el){
    if(el.tagName === 'IFRAME') return;
    var r = el.getBoundingClientRect();
    if(r.width === 0 && r.height === 0) return;
    var a = el.parentElement, sc = false;
    while(a && a !== document.body){
      var ox = getComputedStyle(a).overflowX;
      if(ox === 'auto' || ox === 'scroll'){ sc = true; break; }
      a = a.parentElement;
    }
    if(sc) return;
    if(r.right > mr){ mr = r.right; w0 = el.tagName + '.' + (el.className || ''); }
  });
  OUT.cover.mainR = Math.round(mr); OUT.cover.who = String(w0).slice(0, 40);

  OUT.mainCards = document.querySelectorAll('main > .card').length;
  OUT.err = window.__err.slice().concat(OUT.err);
  var p = document.createElement('pre'); p.id = 'PROBE';
  p.textContent = JSON.stringify(OUT);
  document.body.appendChild(p);
}

function boot(){
  OUT.nav   = document.querySelectorAll('#tabs button').length;
  OUT.views = document.querySelectorAll('section.view').length;
  OUT.st    = window.__KOILON_STATE();
  /* 模块内容挂在影子根上，宿主的 light DOM 永远为空 ⟹ :empty 恒真，
     .modhost:empty::after 那种「加载中」占位会一直印在深色面板底部。这里钉死它。 */
  var mh0 = document.querySelector('.modhost');
  OUT.modAfter = mh0 ? getComputedStyle(mh0, '::after').content : 'no-host';
  OUT.frameHost = document.querySelectorAll('.framehost').length;

  /* light 档：把 iframe 从 DOM 摘掉，避免为了量一个越界去加载 1MB three.js */
  if(LIGHT){
    document.querySelectorAll('iframe[data-frame]').forEach(function(f){
      if(f.parentNode) f.parentNode.removeChild(f);
    });
  }

  /* ① v1 ～ v8：逐页切换，等 rAF（或推一下滑杆）后再量 */
  ['v1','v2','v3','v4','v5','v7','v8'].forEach(function(v){
    step(LIGHT ? 700 : 1900, function(){
      var has = tab(v);
      (function poll(n){
        setTimeout(function(){
          var h = document.querySelector('[data-modhost="' + v + '"]');
          var sr = h && h.shadowRoot;
          var cv = sr && sr.querySelector('canvas');
          var p = cv ? px(cv) : -1;
          if(p <= 3000 && n > 1 && !LIGHT){
            /* 坑④：无头 + 虚拟时间下模块首帧可能永不执行 ⟹ 隔一轮推一次滑杆逼它同步重画。
               原来只在 n===5 推一次，CPU 吃紧时（边构建边跑）照样会读到 0；改成多轮都推。 */
            if(n % 3 === 0){
              var r = sr && sr.querySelector('.panel input[type=range]');
              if(r){ r.dispatchEvent(new Event('input', {bubbles: true})); }
              window.dispatchEvent(new Event('resize'));
            }
            poll(n - 1);
            return;
          }
          OUT.px[v] = p;
          /* 🔴 影子树里的横向溢出从来没被量过 —— 越界检查遍历的是 document.querySelectorAll('main *')，
             进不了 shadowRoot。而原件的 html,body{overflow-x:hidden} 已被改写成 :host{overflow-x:hidden}，
             窄屏下超宽内容会被直接切掉且无法滚动。这里量「影子树最右边缘 - 宿主右边缘」。 */
          if(h){
            var hr = h.getBoundingClientRect(), mx = 0, who = '';
            if(sr){
              [].slice.call(sr.querySelectorAll('*')).forEach(function(el){
                var r = el.getBoundingClientRect();
                if(r.width === 0 && r.height === 0) return;
                if(r.right > mx){ mx = r.right; who = el.tagName + '.' + (el.className || ''); }
              });
            }
            OUT.shover[v] = {over: Math.round(mx - hr.right), host: Math.round(hr.width),
                             who: String(who).slice(0, 40)};
          }
          OUT.tabs[v] = {
            has: has ? 1 : 0,
            act: (document.querySelector('section.view.active') || {}).id || null,
            rows: document.querySelectorAll('#dockBody .drow').length,
            btns: document.querySelectorAll('#dockBody .dbtns button').length,
            reads: document.querySelectorAll('#dockBody .dread .c').length
          };
        }, LIGHT ? 110 : 180);
      })(LIGHT ? 1 : 9);
    });
  });

  if(!LIGHT){
    [['v9', 2600, 2400], ['v10', 2800, 2600], ['v11', 3400, 3200],
     ['v13', 3600, 2200]].forEach(function(trio){
      var v = trio[0], gap = trio[1], wait = trio[2];
      step(gap, function(){
        tab(v);
        setTimeout(function(){
          OUT.tabs[v] = {
            has: 1,
            act: (document.querySelector('section.view.active') || {}).id || null,
            rows: document.querySelectorAll('#dockBody .drow').length,
            btns: document.querySelectorAll('#dockBody .dbtns button').length,
            reads: document.querySelectorAll('#dockBody .dread .c').length
          };
          var f = document.querySelector('iframe[data-frame="' + v + '"]');
          if(!f){ OUT.fr[v] = {ok: 0}; return; }
          var src = f.getAttribute('src') || '';
          var o = {src: src ? 1 : 0, h: Math.round(f.getBoundingClientRect().height),
                   auto: document.body.classList.contains('dock-collapsed') ? 1 : 0};
          try{
            var d = f.contentDocument;
            o.doc = d ? 1 : 0;
            if(d){
              o.rs = d.readyState;
              o.bodyLen = (d.body ? (d.body.textContent || '') : '').length;
              o.canvas = d.querySelectorAll('canvas').length;
              var c0 = d.querySelector('#cv') || d.querySelector('canvas');
              o.cvW = c0 ? c0.width : -1;
              o.cvH = c0 ? c0.height : -1;
              o.pix = c0 ? px(c0) : -1;
              try{ o.three = f.contentWindow.THREE ? 1 : 0; }catch(e){ o.three = -1; }
            }
          }catch(e){ o.doc = 0; o.err = String(e).slice(0, 70); }
          OUT.fr[v] = o;
          try{ f.style.display = 'none'; }catch(e){}     /* 量完就收，别再白跑 rAF */
        }, wait);
      });
    });

    /* ③ 本体页正文关键句（外壳里写的，静态文本，随时可读） */
    step(60, function(){
      function vtext(v){ var s = document.getElementById(v); return s ? (s.textContent || '') : ''; }
      OUT.tok = {
        v9:  ['太极式再循环', '闭合残差', '越界 = 0', '尖/钝比', '黄金比', '只给稳定，不给推力',
              '周行不殆', '阴极阳生'].map(function(k){ return vtext('v9').indexOf(k) >= 0 ? 1 : 0; }),
        v10: ['dθ/dt ≡ d', '36°', '180°', '等变速度', '差半圈相位', '锁相失效', '黄金角',
              'negative 磁荷'].map(function(k){ return vtext('v10').indexOf(k) >= 0 ? 1 : 0; }),
        v11: ['1680', '外程 + 内程', '拼接伪迹', '只挂上一阶最后一匝', '47,819', '49 颗',
              '按阶着色', '7 级'].map(function(k){ return vtext('v11').indexOf(k) >= 0 ? 1 : 0; })
      };
      OUT.flen = {v9: vtext('v9').length, v10: vtext('v10').length, v11: vtext('v11').length,
                  v13: vtext('v13').length};
      OUT.tok.v13 = ['1680 MeV', '4.06×10²³', 'D 级待验证假设', '1.240 pm', '235 倍',
                     '197 倍', '40 个因数', '137.036', '差 601 倍', '换写法']
                    .map(function(k){ return vtext('v13').indexOf(k) >= 0 ? 1 : 0; });
      OUT.tok.v12 = ['无极', 'Ain Soph', '八柱神', 'śūnya', 'Chaos', 'aether',
                     '同数 ≠ 同构', 'dθ/dt ≡ d', '7!/3', '先学会不信']
                    .map(function(k){ return vtext('v12').indexOf(k) >= 0 ? 1 : 0; });
      OUT.flen.v12 = vtext('v12').length;
    });
  }

  /* ③-bis v12 宽表：必须单独量。
     🔴 finish() 只在「最后一个停留的视图」上量越界，别的 section 是 display:none、
     尺寸全 0，被 r.width===0 那一句直接跳过 —— 于是新加的 8 列矩阵从来没被量过。
     这正是「自测绿 ≠ 页面对」的老坑：断言范围比改动小。切过去、等布局、再量一遍。 */
  /* 🔴 全量档必须等 v11 的 3200ms 记录跑完再切 —— 否则切页会把 v11 的 act/帧高/面板
     全读成 v12 的（上一版就栽在这：4 个 FAIL 全是 v11）。light 档不跑 v9–v11，无冲突。 */
  step(LIGHT ? 600 : 3500, function(){
    tab('v12');
    setTimeout(function(){
      var vw = document.documentElement.clientWidth;
      function inScroller(el){
        var a = el.parentElement;
        while(a && a !== document.body){
          var ox = getComputedStyle(a).overflowX;
          if(ox === 'auto' || ox === 'scroll') return true;
          a = a.parentElement;
        }
        return false;
      }
      var o = {
        act: (document.querySelector('section.view.active') || {}).id || null,
        rows: document.querySelectorAll('#dockBody .drow').length,
        btns: document.querySelectorAll('#dockBody .dbtns button').length,
        bodyW: document.body.scrollWidth, clientW: vw, over: 0, list: [],
        auto: document.body.classList.contains('dock-collapsed') ? 1 : 0
      };
      [].slice.call(document.querySelectorAll('#v12 *')).forEach(function(el){
        var r = el.getBoundingClientRect();
        if(r.width === 0 && r.height === 0) return;
        if(r.right > vw + 1.5 || r.left < -1.5){
          if(inScroller(el)) return;               /* 宽表在自己盒子里滑，不算越界 */
          o.over++;
          if(o.list.length < 6) o.list.push(el.tagName + '.' + el.className);
        }
      });
      var tw  = document.querySelector('#v12 .tw');
      var tb  = tw ? tw.querySelector('table') : null;
      o.twW   = tw ? Math.round(tw.clientWidth)  : -1;
      o.twSW  = tw ? Math.round(tw.scrollWidth)  : -1;
      o.tblW  = tb ? Math.round(tb.getBoundingClientRect().width) : -1;
      o.tbls  = document.querySelectorAll('#v12 table.spec').length;
      o.twHint = getComputedStyle(document.querySelector('#v12 .twhint')).display;
      /* 🔴 越界判据（right > vw）抓不到「被面板/竖条盖住」这一类 —— 元素右边缘还在视口内，
         但实际压在 fixed 的 dock 底下。这里单量一条：正文最右边缘 vs dock 左边缘。 */
      var rail = document.getElementById('dock');
      o.railL = Math.round(rail.getBoundingClientRect().left);
      var mr = 0;
      [].slice.call(document.querySelectorAll('main *')).forEach(function(el){
        var r = el.getBoundingClientRect();
        if(r.width === 0 && r.height === 0) return;
        if(inScroller(el)) return;
        if(r.right > mr) mr = r.right;
      });
      o.mainR = Math.round(mr);
      OUT.n12 = o;
    }, LIGHT ? 260 : 420);
  });

  /* ④ 折叠面板：先回 v1（本体页会自动收起，普通页要能自动还原），再手动折叠 / 展开 */
  step(LIGHT ? 1500 : 3600, function(){
    tab('v1');
    setTimeout(function(){
      var dock = document.getElementById('dock');
      OUT.dockW1 = Math.round(dock.getBoundingClientRect().width);
      OUT.restored = document.body.classList.contains('dock-collapsed') ? 0 : 1;
      document.getElementById('dockToggle').click();
      OUT.collapsed = document.body.classList.contains('dock-collapsed');
      OUT.dockW2 = Math.round(dock.getBoundingClientRect().width);
      OUT.vrail = getComputedStyle(document.querySelector('#dock .vrail')).display;
      document.dispatchEvent(new KeyboardEvent('keydown', {key: '\\', bubbles: true}));
      OUT.afterKey = document.body.classList.contains('dock-collapsed');
    }, 600);
  });

  /* ⑤ Ⅶ（v8 双层框架）底部四个按钮 ——
     🔴 原件里写的是 <a href="./koilon双环磁帆3D仿真.html"> 这类**同目录兄弟文件**，
        集成台里根本不存在，用户实测「点了没反应」。构建器已改写成 data-goto，
        外壳用 composedPath() 接管（影子树里的 click 从 document 上看只剩宿主，拿不到 <a>）。
        这里既数锚点，也真的点一次 —— 只查 DOM 存在等于没验。 */
  step(LIGHT ? 900 : 1500, function(){
    tab('v8');
    setTimeout(function(){
      var h = document.querySelector('[data-modhost="v8"]');
      var sr = h && h.shadowRoot;
      var as = sr ? [].slice.call(sr.querySelectorAll('.anchor a')) : [];
      OUT.anchor = {
        n: as.length,
        goto: as.filter(function(a){ return a.dataset && a.dataset.goto; }).length,
        hrefs: as.map(function(a){ return a.getAttribute('href'); })
      };
      if(as.length){ as[0].click(); }
      setTimeout(function(){
        OUT.anchor.clicked = (document.querySelector('section.view.active') || {}).id || null;
        tab('v1');
      }, 500);
    }, 600);
  });

  step(LIGHT ? 1400 : 2100, function(){});
  runNext();
}

if(document.readyState === 'complete') setTimeout(boot, 800);
else window.addEventListener('load', function(){ setTimeout(boot, 800); });
</script>
"""

TAB_ORDER = ['v1', 'v2', 'v3', 'v4', 'v5', 'v7', 'v8', 'v9', 'v10', 'v11', 'v13', 'v12']
TOK = {
    'v9': ['太极式再循环', '闭合残差', '越界 = 0', '尖/钝比', '黄金比',
           '只给稳定，不给推力', '周行不殆', '阴极阳生'],
    'v10': ['dθ/dt ≡ d', '36°', '180°', '等变速度', '差半圈相位', '锁相失效', '黄金角',
            'negative 磁荷'],
    'v11': ['1680', '外程 + 内程', '拼接伪迹', '只挂上一阶最后一匝', '47,819', '49 颗',
            '按阶着色', '7 级'],
    'v13': ['1680 MeV', '4.06×10²³', 'D 级待验证假设', '1.240 pm', '235 倍',
            '197 倍', '40 个因数', '137.036', '差 601 倍', '换写法'],
    'v12': ['无极', 'Ain Soph', '八柱神', 'śūnya', 'Chaos', 'aether',
            '同数 ≠ 同构', 'dθ/dt ≡ d', '7!/3', '先学会不信'],
}


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    html = io.open(SRC, encoding='utf-8').read()
    assert html.count('</body>') == 1
    io.open(PROBE_COPY, 'w', encoding='utf-8', newline='\n').write(
        html.replace('</body>', PROBE + '</body>'))

    port = free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.4)

    ok = fail = 0

    def t(name, cond, extra=''):
        nonlocal ok, fail
        if cond:
            ok += 1
        else:
            fail += 1
            print('   FAIL  %s  %s' % (name, extra))

    jobs = [(1300, ''), (1000, '&light=1'), (758, '&light=1')]
    try:
        for W, q in jobs:
            light = 'light' in q
            userdir = os.path.join(TMP, 'prof%d' % W)
            # 不删 profile：页面带 ?fresh=1 会忽略 localStorage 里的折叠存档，
            # 每次跑都从同一初态开始（rmtree 会被安全钩子拦下，也没必要）。
            budget = 12000 if light else 48000
            cmd = [CHROME, '--headless=new', '--no-first-run', '--no-default-browser-check',
                   '--user-data-dir=' + userdir,
                   '--virtual-time-budget=%d' % budget,
                   '--window-size=%d,1150' % W, '--dump-dom',
                   '--enable-unsafe-swiftshader',
                   'http://127.0.0.1:%d/_probe_koilon_tmp.html?fresh=1%s' % (port, q)]
            r = subprocess.run(cmd, capture_output=True, timeout=600)
            dom = r.stdout.decode('utf-8', 'ignore')
            print('\n=== 宽度 %d（%s）===' % (W, 'light' if light else 'full'))
            m = re.search(r'<pre id="PROBE">(.*?)</pre>', dom, re.S)
            if not m:
                print('   探针没跑出来。stderr 尾部：', r.stderr.decode('utf-8', 'ignore')[-600:])
                fail += 1
                continue
            d = json.loads(m.group(1))

            print('   异常 %d | 越界 %d | body %d/client %d | 导航 %d | 视图 %d | 本体容器 %d'
                  % (len(d['err']), d['over'], d['bodyW'], d['clientW'],
                     d['nav'], d['views'], d['frameHost']))
            print('   模块挂载 %s' % (d['st2']['mounted'],))
            n12p = d.get('n12') or {}
            print('   v12 表=%s tabW=%s 容器=%s 滚动宽=%s 提示=%s'
                  % (n12p.get('tbls'), n12p.get('tblW'), n12p.get('twW'),
                     n12p.get('twSW'), n12p.get('twHint')))
            if not light:
                print('   像素 %s' % (d['px'],))
                for v in ('v9', 'v10', 'v11', 'v13'):
                    o = d['fr'].get(v, {})
                    print('   %s src=%s doc=%s 画布=%s(%sx%s) 像素=%s 高=%s 正文=%s auto=%s'
                          % (v, o.get('src'), o.get('doc'), o.get('canvas'),
                             o.get('cvW'), o.get('cvH'), o.get('pix'), o.get('h'),
                             o.get('bodyLen'), o.get('auto')))

            t('无未捕获异常', len(d['err']) == 0, d['err'][:3])
            t('无越界元素', d['over'] == 0, d['overList'])
            so = d.get('shover') or {}
            worst = max([(o.get('over') or 0) for o in so.values()] or [0])
            t('影子树内也没有横向溢出（模块内容没被切）', worst <= 2,
              {k: (v.get('over'), v.get('who')) for k, v in so.items() if (v.get('over') or 0) > 2})
            t('body 不横向溢出', d['bodyW'] <= d['clientW'] + 1,
              '%d>%d' % (d['bodyW'], d['clientW']))
            t('导航 12 个', d['nav'] == 12, d['nav'])
            t('视图 12 个', d['views'] == 12, d['views'])
            t('4 个本体容器', d['frameHost'] == 4, d['frameHost'])
            t('6 个模块全部挂载', len(d['st2']['mounted']) == 6, d['st2']['mounted'])
            t('折叠后 dock 44px', d['dockW2'] == 44, d['dockW2'])
            t('折叠后竖排标签显示', d['vrail'] == 'block', d['vrail'])
            t('快捷键 \\ 能再展开', d['afterKey'] is False, d['afterKey'])
            t('回普通页自动还原面板', d.get('restored') == 1, d.get('restored'))
            t('展开后 dock ≥ 300px', (d.get('dockW1') or 0) >= 300, d.get('dockW1'))

            n12 = d.get('n12') or {}
            t('v12 切过去了', n12.get('act') == 'v12', n12.get('act'))
            t('v12 无越界元素（宽表已排除）', (n12.get('over') or 0) == 0, n12.get('list'))
            t('v12 body 不横向溢出',
              (n12.get('bodyW') or 0) <= (n12.get('clientW') or 0) + 1,
              '%s>%s' % (n12.get('bodyW'), n12.get('clientW')))
            t('v12 四张表都在', (n12.get('tbls') or 0) == 4, n12.get('tbls'))
            t('v12 宽表有滚动容器', (n12.get('twW') or -1) > 0, n12.get('twW'))
            t('v12 宽表内容未被压扁（表宽 ≥ 940 或未溢出）',
              (n12.get('tblW') or 0) >= min(940, (n12.get('twW') or 0)) - 1,
              'tbl=%s tw=%s' % (n12.get('tblW'), n12.get('twW')))
            t('v12 滚动容器覆盖整张表（表没被压扁）',
              (n12.get('twSW') or 0) >= (n12.get('tblW') or 10 ** 9) - 1,
              'sw=%s tbl=%s' % (n12.get('twSW'), n12.get('tblW')))
            if W <= 1000:
                t('v12 窄屏显示滑动提示', n12.get('twHint') != 'none', n12.get('twHint'))
            t('v12 无参数面板（静态说明页）', (n12.get('rows') or 0) == 0, n12.get('rows'))
            t('v12 自动收起右侧面板（空面板不占宽度）', n12.get('auto') == 1, n12.get('auto'))
            t('正文未被竖排标签条盖住',
              (n12.get('mainR') or 0) <= (n12.get('railL') or 0) + 1,
              'mainR=%s railL=%s' % (n12.get('mainR'), n12.get('railL')))

            bad = [(v, d['tabs'].get(v)) for v in TAB_ORDER
                   if v in d['tabs'] and (d['tabs'][v] or {}).get('act') != v]
            t('已访问页签 active 正确', not bad, bad)
            t('v1 面板 2 滑杆 4 读数',
              d['tabs']['v1']['rows'] == 2 and d['tabs']['v1']['reads'] == 4,
              (d['tabs']['v1']['rows'], d['tabs']['v1']['reads']))
            t('v2 面板有滑杆', d['tabs']['v2']['rows'] >= 3, d['tabs']['v2']['rows'])
            t('v7 面板有动作按钮', d['tabs']['v7']['btns'] >= 2, d['tabs']['v7']['btns'])
            if not light:
                for v in ('v9', 'v10', 'v11', 'v13'):
                    # 「其它本体页」按钮数 = 整页本体总数 - 1（清单现在从 FRAMES 派生，不再手写）
                    t('%s 面板 3 个跳转按钮' % v, d['tabs'][v]['btns'] == 3, d['tabs'][v]['btns'])
                t('4 个 iframe 都拿到 src',
                  all((d['fr'].get(v) or {}).get('src') == 1 for v in ('v9', 'v10', 'v11', 'v13')),
                  {k: (v or {}).get('src') for k, v in d['fr'].items()})
                painted = [v for v in ('v2', 'v3', 'v4', 'v5', 'v7')
                           if (d['px'].get(v) or 0) > 3000]
                t('模块画布画出像素（≥4/5）', len(painted) >= 4, d['px'])
                for v in ('v9', 'v10', 'v11', 'v13'):
                    o = d['fr'].get(v) or {}
                    t('%s 帧内可读' % v, o.get('doc') == 1, o.get('err'))
                    t('%s 帧内有画布' % v, (o.get('canvas') or 0) >= 1, o.get('canvas'))
                    t('%s 帧高 ≥ 500' % v, (o.get('h') or 0) >= 500, o.get('h'))
                    t('%s 帧内有正文' % v, (o.get('bodyLen') or 0) > 1500, o.get('bodyLen'))
                    t('%s 自动收起右侧面板' % v, o.get('auto') == 1, o.get('auto'))
                t('v11 主画布已定尺',
                  ((d['fr'].get('v11') or {}).get('cvW') or 0) > 200,
                  (d['fr'].get('v11') or {}).get('cvW'))
                # v13 是文档页：正文要够长，且它的依赖（Leadbeater 证据链）必须在同目录找得到
                t('v13 正文 ≥ 8000 字',
                  ((d['fr'].get('v13') or {}).get('bodyLen') or 0) > 8000,
                  (d['fr'].get('v13') or {}).get('bodyLen'))
                for v in ('v9', 'v10'):
                    o = d['fr'].get(v) or {}
                    t('%s 画布画出了像素' % v, (o.get('pix') or 0) > 3000, o.get('pix'))
                t('v11 里 THREE 已就位', (d['fr'].get('v11') or {}).get('three') == 1,
                  (d['fr'].get('v11') or {}).get('three'))
                for v, keys in TOK.items():
                    for i, k in enumerate(keys):
                        t('%s 正文含「%s」' % (v, k), d['tok'][v][i] == 1, d['tok'][v][i])
                    t('%s 正文够长' % v, d['flen'][v] > 1600, d['flen'][v])
            if not light:
                a = d.get('anchor') or {}
                t('Ⅶ 底部 4 个按钮都在', a.get('n') == 4, a.get('n'))
                t('Ⅶ 四个按钮都是站内跳转（data-goto）', a.get('goto') == 4, a.get('hrefs'))
                t('Ⅶ 第一个按钮真能把页签切到 Ⅲ', a.get('clicked') == 'v3',
                  'clicked=%s' % a.get('clicked'))
            cv = d.get('cover') or {}
            t('正文右缘没被参数面板盖住',
              (cv.get('mainR') or 0) <= (cv.get('railL') or 0) + 1,
              'mainR=%s railL=%s collapsed=%s who=%s'
              % (cv.get('mainR'), cv.get('railL'), cv.get('collapsed'), cv.get('who')))
            t('模块宿主没有多余的 ::after 占位文字',
              d.get('modAfter') in ('none', 'normal'), d.get('modAfter'))
            t('没有卡片漏在 main 外', d['mainCards'] == 0, d['mainCards'])
    finally:
        httpd.shutdown()
        if '--keep' not in sys.argv and os.path.exists(PROBE_COPY):
            os.remove(PROBE_COPY)

    print('\n==== %d OK / %d FAIL ====' % (ok, fail))
    return 1 if fail else 0


if __name__ == '__main__':
    sys.exit(main())
