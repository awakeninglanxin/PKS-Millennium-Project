# -*- coding: utf-8 -*-
"""验证 ⑲ 视图的 A-0 底本原图：图是否真的加载出来（量 naturalWidth）+ 截图 + 放大开关"""
import io, os, shutil, subprocess, tempfile
from PIL import Image
ROOT = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG'
CHROME = r'C:/Program Files/Google/Chrome/Application/chrome.exe'
OUT = os.path.join(ROOT, '_crops_v19fig')
SRC = os.path.join(ROOT, 'SEG充磁三明治_三种磁场仿真.html')
os.makedirs(OUT, exist_ok=True)

INJECT = u"""
<script>
window.__err=[];
window.addEventListener('error', function(e){ window.__err.push('ERR:'+e.message); }, true);
window.addEventListener('load', function(){
  setTimeout(function(){
    try{ Tabs.show('v19'); }catch(e){ window.__err.push('TABS:'+e.message); }
    setTimeout(function(){
      var f = document.getElementById('fig019raw');
      var im = f ? f.querySelector('img') : null;
      var r = im ? im.getBoundingClientRect() : null;
      var out = {
        err      : window.__err,
        hasFig   : !!f,
        imgSrc   : im ? im.getAttribute('src') : null,
        complete : im ? im.complete : null,
        natural  : im ? (im.naturalWidth + 'x' + im.naturalHeight) : null,
        cssBox   : r ? (Math.round(r.width) + 'x' + Math.round(r.height)) : null,
        figCls   : f ? f.className : null,
        figCount : document.querySelectorAll('.figraw').length,
        h1       : document.querySelector('h1') ? document.querySelector('h1').textContent.trim().slice(-6) : null
      };
      document.title = 'PROBE ' + JSON.stringify(out);
      window.__probe = out;
      /* 打开放大开关，量一次 zoom 后的尺寸 */
      if (f) { f.classList.add('zoom'); }
      window.__zoomW = im ? Math.round(im.getBoundingClientRect().width) : null;
      if (f) { f.classList.remove('zoom'); }
      window.scrollTo(0, 0);
    }, 1200);
  }, 900);
});
</script>
"""

def shot(tag, extra_cam=''):
    src = io.open(SRC, encoding='utf-8').read()
    tmp = os.path.join(ROOT, '_tmp_v19fig.html')
    io.open(tmp, 'w', encoding='utf-8', newline='').write(src.replace(u'</body>', INJECT + u'</body>'))
    ud = tempfile.mkdtemp(prefix='v19f_')
    png = os.path.join(OUT, 'V19FIG_%s.png' % tag)
    url = 'file:///' + tmp.replace('\\', '/')
    subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--hide-scrollbars',
                    '--user-data-dir=' + ud, '--virtual-time-budget=7000',
                    '--window-size=1500,2400', '--screenshot=' + png, url],
                   capture_output=True, timeout=240)
    # 同一份 HTML 再跑一次 --dump-dom 拿 title 里的探针结果
    r = subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--hide-scrollbars',
                        '--user-data-dir=' + tempfile.mkdtemp(prefix='v19d_'),
                        '--virtual-time-budget=7000', '--window-size=1500,2400',
                        '--dump-dom', url], capture_output=True, timeout=240)
    dom = r.stdout.decode('utf-8', 'replace')
    i = dom.find('PROBE ')
    print('--- probe ---')
    print(dom[i:i+700].split('<')[0] if i >= 0 else '(未取到 title 探针)')
    shutil.rmtree(ud, ignore_errors=True)
    try: os.remove(tmp)
    except Exception: pass
    if os.path.exists(png):
        im = Image.open(png); print('shot', tag, im.size)

shot('full')
