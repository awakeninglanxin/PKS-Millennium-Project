# -*- coding: utf-8 -*-
"""IGV 页 Ⅻ 新节验收：三档宽度 + 交互 + 秩一致性（注入式探针，不改源文件）"""
import io, json, os, re, subprocess

SRC = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\IGV飞碟_三环启动与月球航线.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TMP = r"C:\tmp\_igv_xii"
os.makedirs(TMP, exist_ok=True)

PROBE = r"""
<script>
window.__err = [];
window.addEventListener('error', function(e){ window.__err.push(String(e.message)); });
function g(id){ var e=document.getElementById(id); return e ? (e.textContent||'').replace(/[\s\u00a0]+/g,' ').trim() : null; }
function setR(id, v){
  var e = document.getElementById(id); if(!e) return false;
  e.value = String(v);
  e.dispatchEvent(new Event('input', {bubbles:true}));
  return true;
}
function clickCanvas(cv, cx, cy){
  var r = cv.getBoundingClientRect();
  var x = r.left + cx * (r.width / cv.width);
  var y = r.top  + cy * (r.height / cv.height);
  cv.dispatchEvent(new MouseEvent('click', {bubbles:true, clientX:x, clientY:y}));
}
function run(){
  var out = {};
  out.err = window.__err.slice();
  out.nav = document.querySelectorAll('nav.tabs button').length;
  out.sec = document.querySelectorAll('section.view').length;
  out.hasV12 = !!document.getElementById('v12');
  out.nav12 = !!document.querySelector('nav.tabs button[data-v="v12"]');

  /* 切到 Ⅻ */
  var bt = document.querySelector('nav.tabs button[data-v="v12"]');
  if(bt) bt.click();
  out.active = (document.querySelector('section.view.active')||{}).id || null;

  var cv = document.getElementById('cCtl');
  out.hasCanvas = !!cv;
  if(cv){
    var ctx = cv.getContext('2d');
    var d = ctx.getImageData(0,0,cv.width,cv.height).data;
    var nz = 0;
    for(var i=3;i<d.length;i+=4){ if(d[i]!==0) nz++; }
    out.px = nz;
  }
  out.v0 = g('ctlVerdict');

  /* 点 IGV 环正右方（方位 0） */
  if(cv){ clickCanvas(cv, 492+118, 250); out.vIgv0 = g('ctlVerdict'); }
  /* 点 IGV 环正上方（方位 90） */
  if(cv){ clickCanvas(cv, 492, 250-118); out.vIgv90 = g('ctlVerdict'); }
  /* 换 N = 8，仍应 rank 3 */
  setR('sCtlN', 8);
  out.vN8 = g('ctlVerdict');
  /* 卡尔：β=45 默认 */
  if(cv){ clickCanvas(cv, 168+118, 250); out.vC45 = g('ctlVerdict'); }
  setR('sCtlBeta', 0);   out.vC0  = g('ctlVerdict');
  setR('sCtlBeta', 45);  out.vC45b= g('ctlVerdict');
  setR('sCtlBeta', 90);  out.vC90 = g('ctlVerdict');
  /* 画布是否真的重画过（像素数变化） */
  if(cv){
    var ctx2 = cv.getContext('2d');
    var d2 = ctx2.getImageData(0,0,cv.width,cv.height).data, nz2=0;
    for(var i2=3;i2<d2.length;i2+=4){ if(d2[i2]!==0) nz2++; }
    out.px2 = nz2;
  }

  /* 原文关键 token */
  var TXT = (document.body.textContent||'');
  out.tok = ['Reducing power to one magnet','denying power to a certain point',
             'same_span = True','0.2493 g','2.445 m/s','4.70 倍','5.625','30.000',
             'rest at 8.7e-16','8.7e-16','占空比','先倾后移','β = 0',
             '红','e_phi'].map(function(x){ return TXT.indexOf(x)>=0 ? 1:0; });
  /* 回归：Ⅺ 还在 */
  var t11 = document.getElementById('v11');
  out.v11 = t11 ? (t11.textContent||'').length : -1;
  out.v12len = document.getElementById('v12') ? (document.getElementById('v12').textContent||'').length : -1;
  out.tab12 = document.querySelectorAll('#v12 table').length;
  out.ctl = document.querySelectorAll('#v12 .fml').length;
  /* 结构性盲区检查：卡片若被误插在 section 之外，仍会渲染、且 #v12 内的统计看不见它 */
  out.mainCards = document.querySelectorAll('main > .card, main > div.card').length;

  out.bodyW = document.body.scrollWidth; out.clientW = document.documentElement.clientWidth;
  out.over = 0; out.overList = [];
  var vw = document.documentElement.clientWidth;
  [].slice.call(document.querySelectorAll('body *')).forEach(function(el){
    var r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) return;
    if (r.right > vw + 1.5 || r.left < -1.5) {
      var a = el.parentElement, scrolly = false;
      while(a && a !== document.body){
        var ox = getComputedStyle(a).overflowX;
        if(ox === 'auto' || ox === 'scroll'){ scrolly = true; break; }
        a = a.parentElement;
      }
      if(scrolly) return;
      out.over++;
      if (out.overList.length < 6) out.overList.push(el.tagName+'.'+(el.className||'')+' r='+Math.round(r.right));
    }
  });
  var p = document.createElement('pre'); p.id='PROBE'; p.textContent = JSON.stringify(out);
  document.body.appendChild(p);
}
if (document.readyState === 'complete') setTimeout(run, 500);
else window.addEventListener('load', function(){ setTimeout(run, 500); });
</script>
"""

html = io.open(SRC, encoding='utf-8').read()
assert html.count('</body>') == 1
probe_file = os.path.join(TMP, 'probe.html')
io.open(probe_file, 'w', encoding='utf-8', newline='\n').write(html.replace('</body>', PROBE + '</body>'))

ok = fail = 0
def t(name, cond, extra=''):
    global ok, fail
    if cond: ok += 1
    else:
        fail += 1
        print('   FAIL  %s  %s' % (name, extra))

for W in (1300, 1000, 758):
    userdir = os.path.join(TMP, 'prof%d' % W)
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
           '--user-data-dir=' + userdir, '--virtual-time-budget=8000',
           '--window-size=%d,2600' % W, '--dump-dom',
           'file:///' + probe_file.replace('\\', '/')]
    r = subprocess.run(cmd, capture_output=True, timeout=180)
    dom = r.stdout.decode('utf-8', 'ignore')
    m = re.search(r'<pre id="PROBE">(.*?)</pre>', dom, re.S)
    print('\n=== 宽度 %d ===' % W)
    if not m:
        print('   探针没跑出来！stderr 尾部：', r.stderr.decode('utf-8','ignore')[-500:])
        fail += 1
        continue
    d = json.loads(m.group(1))
    print('   异常 %d | 越界 %d | body %d / client %d | nav %d | 节 %d | v12 表 %d | fml %d | 像素 %s→%s'
          % (len(d['err']), d['over'], d['bodyW'], d['clientW'], d['nav'], d['sec'],
             d['tab12'], d['ctl'], d.get('px'), d.get('px2')))
    t('无未捕获异常', len(d['err']) == 0, d['err'])
    t('无越界元素', d['over'] == 0, d['overList'])
    t('body 不横向溢出', d['bodyW'] <= d['clientW'] + 1, '%d>%d' % (d['bodyW'], d['clientW']))
    t('导航 12 个', d['nav'] == 12, d['nav'])
    t('视图 12 个', d['sec'] == 12, d['sec'])
    t('切到 v12', d['active'] == 'v12', d['active'])
    t('画布已绘制', (d.get('px') or 0) > 20000, d.get('px'))
    t('画布重画过', (d.get('px2') or 0) > 20000, d.get('px2'))
    # IGV 默认读数
    v0 = d.get('v0') or ''
    t('默认选中 IGV 第 0 格', 'IGV 第 0 格' in v0, v0[:100])
    t('默认 rank=3', 'rank = 3' in v0, v0[:120])
    t('默认含不产生偏航', '不产生偏航' in v0, '')
    v1 = d.get('vIgv0') or ''
    t('点正右 ⟹ 方位 0.000°', '方位 0.000°' in v1, v1[:100])
    v2 = d.get('vIgv90') or ''
    t('点正上 ⟹ 方位 90.000°', '方位 90.000°' in v2, v2[:100])
    vN = d.get('vN8') or ''
    t('N=8 仍 rank 3', 'rank = 3' in vN, vN[:120])
    # 卡尔三档
    for key, want, label in (('vC0', 'rank = 3', 'β=0 rank 3'),
                             ('vC45b', 'rank = 3', 'β=45 rank 3'),
                             ('vC90', 'rank = 2', 'β=90 rank 2')):
        val = d.get(key) or ''
        t(label, want in val, val[:120])
    t('β=90 判语纯径向', '纯径向' in (d.get('vC90') or ''), (d.get('vC90') or '')[:120])
    # 关键 token
    toks = d['tok']
    names = ['Reducing power', 'denying power', 'same_span', '0.2493 g', '2.445', '4.70 倍',
             '5.625', '30.000', '8.7e-16a', '8.7e-16', '占空比', '先倾后移', 'β = 0', '红', 'e_phi']
    for i, nm in enumerate(names):
        t('正文含 %s' % nm, i < len(toks) and toks[i] == 1, toks[i] if i < len(toks) else None)
    t('Ⅺ 未受影响', (d.get('v11') or 0) > 8000, d.get('v11'))
    t('Ⅻ 正文够长', (d.get('v12len') or 0) > 9000, d.get('v12len'))
    t('Ⅻ 有 14 张表', d['tab12'] == 14, d['tab12'])
    t('无卡片漏在 section 外', d.get('mainCards') == 0, d.get('mainCards'))

print('\n==== %d OK / %d FAIL ====' % (ok, fail))
