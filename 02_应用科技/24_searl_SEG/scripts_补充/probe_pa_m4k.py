# -*- coding: utf-8 -*-
"""页 A ⑫-K 的三档宽度真机验收（注入式探针，不改源文件）"""
import io, json, os, re, subprocess, sys

SRC = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\编者个人领悟\瑟尔幻方真理表_即时生成.html"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TMP = r"C:\tmp\_pa_m4k"
os.makedirs(TMP, exist_ok=True)

PROBE = r"""
<script>
window.__err = [];
window.addEventListener('error', function(e){ window.__err.push(String(e.message)); });
function txt(el){ return el ? (el.textContent||'').replace(/[\s\u00a0]+/g,' ').trim() : null; }
function run(){
  var out = {};
  out.err = window.__err.slice();
  /* ⑫ 标签页必须真的切过去，否则 section 是 display:none，所有 rect 都是 0，越界测不出来 */
  try{ switchTab('miq'); }catch(e){ out.err.push('switchTab:'+e.message); }
  out.tabOn = (function(){ var s=document.getElementById('tab-miq'); return !!(s && s.className.indexOf('on')>=0); })();

  out.k0 = txt(document.getElementById('mq2K0'));
  out.k1 = txt(document.getElementById('mq2K1'));
  out.k2 = txt(document.getElementById('mq2K2'));
  out.k3 = txt(document.getElementById('mq2K3'));
  out.k1len = (document.getElementById('mq2K1')||{}).innerHTML ? document.getElementById('mq2K1').innerHTML.length : 0;
  out.mini = document.querySelectorAll('#mq2K1 table.m4km, #mq2K2 table.m4km').length;
  out.pdCell = document.querySelectorAll('#mq2K1 td.pdm').length;
  out.asCell = document.querySelectorAll('#mq2K1 td.asm').length;

  out.bodyW = document.body.scrollWidth;
  out.clientW = document.documentElement.clientWidth;
  /* 越界判定：祖先里有 overflow-x 不是 visible 的，属于「容器内正常滚动」，不算越界 */
  var vw = document.documentElement.clientWidth;
  out.over = 0; out.overList = [];
  [].slice.call(document.querySelectorAll('body *')).forEach(function(el){
    var r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) return;
    if (r.right <= vw + 1.5 && r.left >= -1.5) return;
    var p = el.parentNode, guard = false;
    while (p && p !== document.body) {
      var ox = window.getComputedStyle(p).overflowX;
      if (ox === 'auto' || ox === 'scroll' || ox === 'hidden') { guard = true; break; }
      p = p.parentNode;
    }
    if (guard) return;
    out.over++;
    if (out.overList.length < 8) out.overList.push(el.tagName + '.' + (el.className || '') + ' r=' + Math.round(r.right));
  });
  /* ⑫-K 卡片自身宽度不得超出视口 */
  var kc = document.getElementById('mq2K0');
  if (kc) { var kr = kc.getBoundingClientRect(); out.kW = Math.round(kr.width); out.kR = Math.round(kr.right); }
  out.tables = document.querySelectorAll('#tab-miq table').length;

  var p = document.createElement('pre'); p.id = 'PROBE'; p.textContent = JSON.stringify(out);
  document.body.appendChild(p);
}
if (document.readyState === 'complete') setTimeout(run, 1600);
else window.addEventListener('load', function(){ setTimeout(run, 1600); });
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
           '--user-data-dir=' + userdir, '--virtual-time-budget=15000',
           '--window-size=%d,2400' % W, '--dump-dom',
           'file:///' + probe_file.replace('\\', '/')]
    r = subprocess.run(cmd, capture_output=True, timeout=300)
    dom = r.stdout.decode('utf-8', 'ignore')
    m = re.search(r'<pre id="PROBE">(.*?)</pre>', dom, re.S)
    print('\n=== 宽度 %d ===' % W)
    if not m:
        print('   探针没跑出来！stderr 尾部：', r.stderr.decode('utf-8', 'ignore')[-500:])
        fail += 1
        continue
    d = json.loads(m.group(1))
    print('   异常 %d | 越界 %d | body %d / client %d | ⑫ 已切 %s | 小方阵 %d | 绿格 %d 橙格 %d | 表 %d'
          % (len(d['err']), d['over'], d['bodyW'], d['clientW'], d['tabOn'], d['mini'], d['pdCell'], d['asCell'], d['tables']))
    if d['over']: print('   越界清单：', d['overList'])
    t('无未捕获异常', len(d['err']) == 0, d['err'][:3])
    t('⑫ 标签页已激活', d['tabOn'] is True, d['tabOn'])
    t('无越界元素', d['over'] == 0, d['overList'])
    t('body 不横向溢出', d['bodyW'] <= d['clientW'] + 1, '%d>%d' % (d['bodyW'], d['clientW']))
    t('⑫-K 卡片右边界不越视口', d.get('kR', 0) <= d['clientW'] + 1, '%s>%s' % (d.get('kR'), d['clientW']))
    # 四块都渲染了
    t('⓵ 计数块已渲染', d['k0'] and '7,040' in d['k0'] and '880' in d['k0'], (d['k0'] or '')[:80])
    t('⓶ 分层块已渲染', d['k1'] and '48+48+784' in d['k1'] and '100%' in d['k1'], (d['k1'] or '')[:80])
    t('⓷ 覆盖率块已渲染', d['k2'] and '0.341%' in d['k2'], (d['k2'] or '')[:80])
    t('⓸ 签名块已渲染', d['k3'] and '双射' in d['k3'] and '7,040' in d['k3'], (d['k3'] or '')[:80])
    t('小方阵共 8 个（3 + 5）', d['mini'] == 8, d['mini'])
    t('绿格 4 个（一条折对角）', d['pdCell'] == 4, d['pdCell'])
    t('橙格 4 个（左上 2x2）', d['asCell'] == 4, d['asCell'])
    t('十三条路线 13 行都列出来了', d['k2'] and d['k2'].count('能') >= 5 and d['k2'].count('不能') >= 8, '')

print('\n=== 汇总：%d OK / %d FAIL ===' % (ok, fail))
sys.exit(0 if fail == 0 else 2)
