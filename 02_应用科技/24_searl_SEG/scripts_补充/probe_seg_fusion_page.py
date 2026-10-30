# -*- coding: utf-8 -*-
"""三档宽度真机验收 + 六个数盘默认值核对（注入式探针，不改源文件）"""
import io, json, os, re, subprocess, sys, tempfile

SRC = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TMP = r"C:\tmp\_seg_fusion"
os.makedirs(TMP, exist_ok=True)

PROBE = r"""
<script>
window.__err = [];
window.addEventListener('error', function(e){ window.__err.push(String(e.message)); });
function g(id){ var e=document.getElementById(id); return e ? (e.textContent||'').replace(/[\s\u00a0]+/g,' ').trim() : null; }
function igbtn(txt){
  var b=[].slice.call(document.querySelectorAll('.ig .presets button'));
  for(var i=0;i<b.length;i++){ if((b[i].textContent||'').indexOf(txt)>=0) return b[i]; }
  return null;
}
function run(){
  var out = {};
  out.err = window.__err.slice();
  out.heads = [].slice.call(document.querySelectorAll('h2')).map(function(h){ return h.textContent.trim().slice(0,28); });
  ['hOut','eOut','mOut','rOut','fOut','oOut','kOut','pOut'].forEach(function(k){ out[k] = g(k); });
  /* ---- 2.5 交互图：三次点击 ----
     ⚠ 点击必须放在 load 之后（此处已是），否则监听还没绑定 */
  out.ig0 = g('igRd');
  out.igKids = document.getElementById('igSvg') ? document.getElementById('igSvg').children.length : -1;
  var b300 = igbtn('室温');
  if(b300){ b300.click(); out.ig300 = g('igRd'); }
  var bC = document.getElementById('igCrit');
  if(bC){ bC.click(); out.igCrit = g('igRd'); }
  var bK = igbtn('卡诺');
  if(bK){ bK.click(); if(bC) bC.click(); out.igK = g('igRd'); }
  /* ---- 7.5 DPU 比能量算盘 ---- */
  out.s75 = !!document.getElementById('s75');
  out.nav75 = !!document.querySelector('.nav a[href="#s75"]');
  out.h3 = document.querySelectorAll('h3').length;
  out.txt760 = (document.body.textContent || '').indexOf('760 MJ/kg') >= 0;
  /* ---- 7.5.7-bis Searl 原页对账 ---- */
  out.s757 = !!document.getElementById('s757bis');
  var TXT = (document.body.textContent || '');
  out.t4455 = TXT.indexOf('4455') >= 0;
  out.t8th  = TXT.indexOf('the 8th time') >= 0;
  out.t2u   = TXT.indexOf('2 units') >= 0;
  out.tGrp   = TXT.indexOf('GROUP 1 = 奇数阶') >= 0;
  out.tNine = TXT.indexOf('九组全表') >= 0;
  /* ---- 7.5.7-ter 差值规律落到充磁 ---- */
  out.s757ter = !!document.getElementById('s757ter');
  out.tBias = TXT.indexOf('永磁底场') >= 0;
  out.tFour = TXT.indexOf('只能取 {0, 2, 4}') >= 0;
  out.tTri  = TXT.indexOf('(4, 10, 25)') >= 0;
  /* ---- 7.5.6-bis 铜 vs 铝 ---- */
  out.s756bis = !!document.getElementById('s756bis');
  out.tPat  = TXT.indexOf('Alleged electric or magnetic perpetua mobilia') >= 0;
  out.tAlPw = TXT.indexOf('aluminum powder') >= 0;
  out.tOx   = TXT.indexOf('10\u00b9\u2074') >= 0;
  out.cu0 = g('cuOut');
  var eCT = document.getElementById('cuT');
  if (eCT) { eCT.value = '2'; eCT.dispatchEvent(new Event('input', {bubbles: true})); out.cu2 = g('cuOut'); }
  var eCP = document.getElementById('cuP');
  if (eCP) { eCP.value = '0.05'; eCP.dispatchEvent(new Event('input', {bubbles: true})); out.cuLow = g('cuOut'); }
  out.dp0 = g('dpOut');
  var eP = document.getElementById('dpP');
  if (eP) { eP.value = '1000'; eP.dispatchEvent(new Event('input', {bubbles: true})); out.dpLow = g('dpOut'); }
  /* ---- 7.5.7-bis 差值插图与真幻方实测表 ---- */
  out.figN   = document.querySelectorAll('figure.fig svg').length;
  out.figTxt = (document.querySelector('figure.fig svg')
                ? document.querySelector('figure.fig svg').textContent : '');
  out.figNum = (out.figTxt.match(/\d+/g) || []).length;
  out.tDurer = TXT.indexOf('丢勒方') >= 0;
  out.tTen   = TXT.indexOf('10 个双偶阶') >= 0;
  out.tKin   = TXT.indexOf('整整一格') >= 0;
  out.tD2F   = TXT.indexOf('Squares42-d2F') >= 0;
  /* ---- 7.5.9 空气 / 玻色子对 ---- */
  out.airH = !!document.getElementById('s759');
  out.airTab = 0;
  (function(){
    var h = document.getElementById('s759');
    if (!h) return;
    var e = h.nextElementSibling;
    while (e && e.tagName !== 'H2' && e.tagName !== 'H3') {
      if (e.tagName === 'TABLE') out.airTab++;
      e = e.nextElementSibling;
    }
  })();
  out.airTok = ['180.5 kJ/mol', '10⁻³⁹⁴', '3.44×10²³', '4.4×10⁸',
                '8.47×10¹³', '11.8 g/s', '39.4 MeV', '12.20 MeV', '1.02 吨']
                .map(function(x){ return TXT.indexOf(x) >= 0 ? 1 : 0; });
  /* ---- 7.5.10 库珀对 + 钕集电层 ---- */
  out.colH = !!document.getElementById('s7510');
  out.colTab = 0;
  (function(){
    var h = document.getElementById('s7510');
    if (!h) return;
    var e = h.nextElementSibling;
    while (e && e.tagName !== 'H2' && e.tagName !== 'H3') {
      if (e.tagName === 'TABLE') out.colTab++;
      e = e.nextElementSibling;
    }
  })();
  out.colTok = ['643', '38.3×', '3.00×10⁸', '5.61×10⁷', '4 053 kg/s',
                '2.22×10³³', '4.495×10⁻²²', '1.9×10¹⁴', '6.0×10⁻⁶',
                '292 K', '−2.32 V', 'US9871431B2', '3.76×10⁻²', '9.4×10⁶']
                .map(function(x){ return TXT.indexOf(x) >= 0 ? 1 : 0; });
  /* ---- 7.5.12 钕粉/向心降温/专利归属 ---- */
  out.powH = !!document.getElementById('s7512');
  out.powTab = 0;
  (function(){
    var h = document.getElementById('s7512');
    if (!h) return;
    var e = h.nextElementSibling;
    while (e && e.tagName !== 'H2' && e.tagName !== 'H3') {
      if (e.tagName === 'TABLE') out.powTab++;
      e = e.nextElementSibling;
    }
  })();
  out.powTok = ['Kirk Miller', 'never completed', 'electron reservoir', 'pyrophoric',
                'Schauberger', 'Nottingham', 'Ranque', '2 715 atm', '1.91 µs',
                '1.47 毫开', '882 m²/kg', '2.66 µs']
                .map(function(x){ return TXT.indexOf(x) >= 0 ? 1 : 0; });
  /* ---- 7.5.14 控制权限 ---- */
  out.ctlH = !!document.getElementById('s7514');
  out.ctlTab = 0;
  (function(){
    var h = document.getElementById('s7514');
    if (!h) return;
    var e = h.nextElementSibling;
    while (e && e.tagName !== 'H2' && e.tagName !== 'H3') {
      if (e.tagName === 'TABLE') out.ctlTab++;
      e = e.nextElementSibling;
    }
  })();
  out.ctlTok = ['κ = R cot β', '25.602', '11.882', '7 192 倍', '1.23×10⁷ g',
                '98.7 吨 TNT', '2458 倍', '212.4 W', '1400 var', '6.4 天',
                '0.577 g', '+15.5%', '倾角交替 ±45°', '2.23 TPa', '412.9 GJ',
                'US2912244A', 'Naing', 'Paul Hill']
                .map(function(x){ return TXT.indexOf(x) >= 0 ? 1 : 0; });
  /* ---- 7.5.14 第九节：外部对照 ---- */
  out.extH = !!document.getElementById('s7514-ext');
  out.extTok = ['Project Vimana', 'Twelve controls in a circle', '2026-10-30',
                '361K', '84K', '53K', 'Vaimānika Śāstra', 'poor concoctions',
                'IISc', 'the switching and control system',
                'dT/dp = 1.454', '每 atm 只降 1.47 毫开',
                'Fz、Mx、My', '不能平移，不能偏航', '保不住动量']
                .map(function(x){ return TXT.indexOf(x) >= 0 ? 1 : 0; });
  /* 九节表格：第 1 列（集）与第 3 列（播放·上线）逐行串起来，锁住「三集、三个量级」 */
  out.extCol = [].slice.call(document.querySelectorAll('table'))
      .filter(function(tb){ return (tb.textContent || '').indexOf('Twelve controls in a circle') >= 0; })
      .map(function(tb){
        var rows = [].slice.call(tb.querySelectorAll('tr')).slice(1);
        return rows.map(function(tr){ return ((tr.children[0] || {}).textContent || '').trim(); }).join(',')
          + ' | ' +
          rows.map(function(tr){ return ((tr.children[2] || {}).textContent || '').trim(); }).join(',');
      }).join('|');

  /* 倾角表第 3 列（rank）逐行串起来 —— 用来验「倾斜只换捆法、不换个数」 */
  out.ctlRank = [].slice.call(document.querySelectorAll('table'))
      .filter(function(tb){ return (tb.textContent || '').indexOf('单环倾角 β') >= 0; })
      .map(function(tb){
        return [].slice.call(tb.querySelectorAll('tr')).slice(1)
          .map(function(tr){ return ((tr.children[2] || {}).textContent || '').trim(); })
          .join(',');
      }).join('|');

  /* ---- 7.5.13 等离子化 + Papp ---- */
  out.plsH = !!document.getElementById('s7513');
  out.plsTab = 0;
  (function(){
    var h = document.getElementById('s7513');
    if (!h) return;
    var e = h.nextElementSibling;
    while (e && e.tagName !== 'H2' && e.tagName !== 'H3') {
      if (e.tagName === 'TABLE') out.plsTab++;
      e = e.nextElementSibling;
    }
  })();
  out.plsTok = ['31.1 kJ', '0.72 g', '0.417 秒', '5264 atm', '1.57×10⁶ K',
                '202.9 eV', '584 kW', '5.84×10⁻⁷', '28.7 nm', '16.1 kg/s',
                '300 kg/s', '477 atm', '565 W', '138 天', '14.85 eV',
                '5657 J/mol', '3.6×10⁻²', 'equalizes the total charge',
                'US3,670,494', 'Po-210']
                .map(function(x){ return TXT.indexOf(x) >= 0 ? 1 : 0; });
  out.bodyW = document.body.scrollWidth; out.clientW = document.documentElement.clientWidth;
  out.over = 0; out.overList = [];
  var vw = document.documentElement.clientWidth;
  [].slice.call(document.querySelectorAll('body *')).forEach(function(el){
    var r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) return;
    if (r.right > vw + 1.5 || r.left < -1.5) {
      out.over++;
      if (out.overList.length < 6) out.overList.push(el.tagName + '.' + (el.className||'') + ' r=' + Math.round(r.right));
    }
  });
  out.links = document.querySelectorAll('a[href]').length;
  out.tables = document.querySelectorAll('table').length;
  out.h2 = out.heads.length;
  var p = document.createElement('pre'); p.id = 'PROBE'; p.textContent = JSON.stringify(out);
  document.body.appendChild(p);
}
if (document.readyState === 'complete') setTimeout(run, 400);
else window.addEventListener('load', function(){ setTimeout(run, 400); });
</script>
"""

html = io.open(SRC, encoding='utf-8').read()
assert html.count('</body>') == 1
probe_file = os.path.join(TMP, 'probe.html')
io.open(probe_file, 'w', encoding='utf-8', newline='\n').write(html.replace('</body>', PROBE + '</body>'))

pairs = [
    ('hOut', ['361.8', '17.4']),
    ('eOut', ['2.00×10^6', '17.7', '67.8']),
    ('mOut', ['1.69×10^9', '26310', '4.81', '还弱 64']),
    ('rOut', ['343233', '4.98', '1.97', '共振区']),
    ('fOut', ['2.25×10^23', '50667']),
    ('oOut', ['15.4', '1.31']),
    ('kOut', ['99.999996%', '40000', '5.60×10^7', '0.0714']),
    ('pOut', ['1.00×10^6', '1879', '0.999999998', '10.6']),
]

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
           '--window-size=%d,2400' % W, '--dump-dom',
           'file:///' + probe_file.replace('\\', '/')]
    r = subprocess.run(cmd, capture_output=True, timeout=180)
    dom = r.stdout.decode('utf-8', 'ignore')
    m = re.search(r'<pre id="PROBE">(.*?)</pre>', dom, re.S)
    print('\n=== 宽度 %d === mm' % W)
    if not m:
        print('   探针没跑出来！stderr 尾部：', r.stderr.decode('utf-8','ignore')[-400:])
        fail += 1
        continue
    d = json.loads(m.group(1))
    print('   未捕获异常 %d | 越界元素 %d | body %d / client %d | h2 %d | 表格 %d | 链接 %d'
          % (len(d['err']), d['over'], d['bodyW'], d['clientW'], d['h2'], d['tables'], d['links']))
    t('无未捕获异常', len(d['err']) == 0, d['err'])
    t('无越界元素', d['over'] == 0, d['overList'])
    t('body 不横向溢出', d['bodyW'] <= d['clientW'] + 1, '%d>%d' % (d['bodyW'], d['clientW']))
    t('14 个 h2', d['h2'] == 14, d['h2'])
    t('表格 ≥ 41', d['tables'] >= 41, d['tables'])
    t('h3 ≥ 28', d.get('h3', 0) >= 28, d.get('h3'))
    for k, needles in pairs:
        val = d.get(k) or ''
        for nd in needles:
            t('%s 含 %s' % (k, nd), nd in val, val[:120])
    # ---- 7.5.7-bis 插图 ----
    t('差值插图只 1 张', d.get('figN', 0) == 1, d.get('figN'))
    t('插图内有 16 格数字', d.get('figNum', 0) >= 30, d.get('figNum'))
    for nd in ('把蓝框那四格抽出来', '21', '13', '16', '18', '左上角那块'):
        t('插图含 %s' % nd, nd in (d.get('figTxt') or ''), '')
    t('正文提丢勒方', d.get('tDurer') is True)
    t('正文提 10 个双偶阶', d.get('tTen') is True)
    t('正文提「整整一格」', d.get('tKin') is True)
    t('正文提 d2F 出处', d.get('tD2F') is True)
    # ---- 7.5.9 空气 / 玻色子对 ----
    t('7.5.9 小节存在', d.get('airH') is True)
    t('7.5.9 内 6 张表', d.get('airTab', 0) == 6, d.get('airTab'))
    toks = ('180.5 kJ/mol', '10⁻³⁹⁴', '3.44×10²³', '4.4×10⁸',
            '8.47×10¹³', '11.8 g/s', '39.4 MeV', '12.20 MeV', '1.02 吨')
    flags = d.get('airTok') or []
    for k, nd in enumerate(toks):
        t('7.5.9 含 %s' % nd, k < len(flags) and flags[k] == 1, flags[k] if k < len(flags) else None)
    # ---- 7.5.10 库珀对 + 钕集电层 ----
    t('7.5.10 小节存在', d.get('colH') is True)
    t('7.5.10 内 9 张表', d.get('colTab', 0) == 9, d.get('colTab'))
    ctoks = ('643', '38.3×', '3.00×10⁸', '5.61×10⁷', '4 053 kg/s',
             '2.22×10³³', '4.495×10⁻²²', '1.9×10¹⁴', '6.0×10⁻⁶',
             '292 K', '−2.32 V', 'US9871431B2', '3.76×10⁻²', '9.4×10⁶')
    cflags = d.get('colTok') or []
    for k, nd in enumerate(ctoks):
        t('7.5.10 含 %s' % nd, k < len(cflags) and cflags[k] == 1,
          cflags[k] if k < len(cflags) else None)
    # ---- 7.5.12 钕粉/向心降温/专利归属 ----
    t('7.5.12 小节存在', d.get('powH') is True)
    t('7.5.12 内 9 张表', d.get('powTab', 0) == 9, d.get('powTab'))
    ptoks = ('Kirk Miller', 'never completed', 'electron reservoir', 'pyrophoric',
             'Schauberger', 'Nottingham', 'Ranque', '2 715 atm', '1.91 µs',
             '1.47 毫开', '882 m²/kg', '2.66 µs')
    pflags = d.get('powTok') or []
    for k, nd in enumerate(ptoks):
        t('7.5.12 含 %s' % nd, k < len(pflags) and pflags[k] == 1,
          pflags[k] if k < len(pflags) else None)
    # ---- 7.5.13 等离子化 + Papp ----
    t('7.5.13 小节存在', d.get('plsH') is True)
    t('7.5.13 内 11 张表', d.get('plsTab', 0) == 11, d.get('plsTab'))
    ltoks = ('31.1 kJ', '0.72 g', '0.417 秒', '5264 atm', '1.57×10⁶ K',
             '202.9 eV', '584 kW', '5.84×10⁻⁷', '28.7 nm', '16.1 kg/s',
             '300 kg/s', '477 atm', '565 W', '138 天', '14.85 eV',
             '5657 J/mol', '3.6×10⁻²', 'equalizes the total charge',
             'US3,670,494', 'Po-210')
    lflags = d.get('plsTok') or []
    for k, nd in enumerate(ltoks):
        t('7.5.13 含 %s' % nd, k < len(lflags) and lflags[k] == 1,
          lflags[k] if k < len(lflags) else None)
    # ---- 7.5.14 控制权限 ----
    t('7.5.14 小节存在', d.get('ctlH') is True)
    t('7.5.14 内 7 张表（含第九节外部对照表）', d.get('ctlTab', 0) == 7, d.get('ctlTab'))
    ctoks = ('κ = R cot β', '25.602', '11.882', '7 192 倍', '1.23×10⁷ g',
             '98.7 吨 TNT', '2458 倍', '212.4 W', '1400 var', '6.4 天',
             '0.577 g', '+15.5%', '倾角交替 ±45°', '2.23 TPa', '412.9 GJ',
             'US2912244A', 'Naing', 'Paul Hill')
    cflags = d.get('ctlTok') or []
    for k, nd in enumerate(ctoks):
        t('7.5.14 含 %s' % nd, k < len(cflags) and cflags[k] == 1,
          cflags[k] if k < len(cflags) else None)
    t('7.5.14 倾角表 rank 列为 3,3,3,3,3,3,2',
      (d.get('ctlRank') or '').strip() == '3,3,3,3,3,3,2', d.get('ctlRank'))
    # ---- 7.5.14 第九节：外部对照 ----
    t('7.5.14 有第九节（s7514-ext）', d.get('extH') is True)
    etoks = ('Project Vimana', 'Twelve controls in a circle', '2026-10-30',
             '361K', '84K', '53K', 'Vaimānika Śāstra', 'poor concoctions',
             'IISc', 'the switching and control system',
             'dT/dp = 1.454', '每 atm 只降 1.47 毫开',
             'Fz、Mx、My', '不能平移，不能偏航', '保不住动量')
    eflags = d.get('extTok') or []
    for k, nd in enumerate(etoks):
        t('7.5.14-九 含 %s' % nd, k < len(eflags) and eflags[k] == 1,
          eflags[k] if k < len(eflags) else None)
    t('7.5.14-九 三集 × 播放量锁死',
      (d.get('extCol') or '').strip() == 'Ep 1,Ep 2,插播 | 84K · 2 周前,361K · 12 天前,53K · 2 天前',
      d.get('extCol'))

    # ---- 2.5 交互图 ----
    t('SVG 有内容', d.get('igKids', 0) > 20, d.get('igKids'))
    for nd in ('99.999996%', '净正', '5604 K', '5604'):
        t('默认读数含 %s' % nd, nd in (d.get('ig0') or ''), (d.get('ig0') or '')[:160])
    for nd in ('净负', '18.9 倍'):
        t('室温读数含 %s' % nd, nd in (d.get('ig300') or ''), (d.get('ig300') or '')[:160])
    for nd in ('恰好打平', '5604'):
        t('临界读数含 %s' % nd, nd in (d.get('igCrit') or ''), (d.get('igCrit') or '')[:160])
    for nd in ('恰好打平', '4×(1+74) = 300 K'):
        t('卡诺自检含 %s' % nd, nd in (d.get('igK') or ''), (d.get('igK') or '')[:160])
    # ---- 7.5 DPU ----
    t('存在 #s75 锚点', d.get('s75') is True, d.get('s75'))
    t('导航含 #s75', d.get('nav75') is True, d.get('nav75'))
    t('正文含 760 MJ/kg', d.get('txt760') is True, d.get('txt760'))
    for nd in ('760', '121', '17.28', '化学不可能'):
        t('dpOut 默认含 %s' % nd, nd in (d.get('dp0') or ''), (d.get('dp0') or '')[:160])
    # ---- 7.5.7-bis ----
    t('存在 #s757bis 锚点', d.get('s757') is True, d.get('s757'))
    t('正文含 4455', d.get('t4455') is True, d.get('t4455'))
    t('正文含 the 8th time（原文语）', d.get('t8th') is True, d.get('t8th'))
    t('正文含 2 units（2205/2835 同组）', d.get('t2u') is True, d.get('t2u'))
    t('正文含「九组全表」', d.get('tNine') is True, d.get('tNine'))
    t('正文含 GROUP 1 = 奇数阶', d.get('tGrp') is True, d.get('tGrp'))
    # ---- 7.5.7-ter ----
    t('存在 #s757ter 锚点', d.get('s757ter') is True, d.get('s757ter'))
    t('正文含「永磁底场」', d.get('tBias') is True, d.get('tBias'))
    t('正文含「只能取 {0, 2, 4}」', d.get('tFour') is True, d.get('tFour'))
    t('正文含 (4, 10, 25)', d.get('tTri') is True, d.get('tTri'))
    # ---- 7.5.6-bis ----
    t('存在 #s756bis 锚点', d.get('s756bis') is True, d.get('s756bis'))
    t('正文含 CPC 类名 perpetua mobilia', d.get('tPat') is True, d.get('tPat'))
    t('正文含 aluminum powder（权 36）', d.get('tAlPw') is True, d.get('tAlPw'))
    t('正文含 Al2O3 的 10^14 Ω·cm', d.get('tOx') is True, d.get('tOx'))
    for nd in ('13.2', '51%', '1.7 mm', '2.06'):
        t('cuOut 默认含 %s' % nd, nd in (d.get('cu0') or ''), (d.get('cu0') or '')[:200])
    t('铜厚改 2 mm ⟹ 铝要 3.4 mm', '3.4' in (d.get('cu2') or ''), (d.get('cu2') or '')[:200])
    t('功率降到 0.05 MW ⟹ 转「已进预算」',
      '已进预算' in (d.get('cuLow') or ''), (d.get('cuLow') or '')[:200])
    t('dpOut 降到 1000 W 后转「化学可解释」',
      '化学可解释' in (d.get('dpLow') or ''), (d.get('dpLow') or '')[:160])
    if W == 1300:
        print('   dp0    %s' % (d.get('dp0') or '')[:300])
        print('   dpLow  %s' % (d.get('dpLow') or '')[:300])
        for k, _ in pairs:
            print('   %-5s %s' % (k, (d.get(k) or '')[:200]))
        print('   ig0    %s' % (d.get('ig0') or '')[:300])
        print('   ig300  %s' % (d.get('ig300') or '')[:300])
        print('   igCrit %s' % (d.get('igCrit') or '')[:300])
        print('   igK    %s' % (d.get('igK') or '')[:300])
        print('   h2 列表：' + ' | '.join(d['heads']))

print('\n合计：OK %d / FAIL %d' % (ok, fail))
sys.exit(1 if fail else 0)
