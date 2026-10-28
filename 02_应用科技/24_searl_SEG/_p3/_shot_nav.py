# -*- coding: utf-8 -*-
"""专截母页页首新增的「🔗 飞碟科技子页」导航块及其周边。"""
import io, os, re, json, shutil, subprocess, tempfile
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(ROOT, '_crops_subpage')
os.makedirs(OUT, exist_ok=True)

JOBS = [('SEGnav', 'SEG充磁三明治_三种磁场仿真.html'),
        ('IGVnav', 'IGV飞碟_三环启动与月球航线.html')]

PROBE = u"""
<div id="__dbg" style="position:fixed;left:0;top:0;z-index:99999;background:#fff;
     font:12px monospace;color:#000;padding:2px"></div>
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var sn=document.querySelector('.subnav');
    var o={}, r;
    if(sn){
      r = sn.getBoundingClientRect();
      o.y=Math.round(r.top+window.pageYOffset);
      o.h=Math.round(r.height);
      o.w=Math.round(r.width);
      o.links=sn.querySelectorAll('a.snlink').length;
      o.txt=sn.textContent.replace(/\\s+/g,' ').slice(0,120);
    }
    document.getElementById('__dbg').textContent='DBG|'+JSON.stringify(o);
  }, 900);
});
</script>
"""

for tag, fname in JOBS:
    src = io.open(os.path.join(ROOT, fname), encoding='utf-8').read()
    pp = os.path.join(ROOT, '_tmp_nav_%s.html' % tag)
    io.open(pp, 'w', encoding='utf-8', newline='').write(
        src.replace(u'</body>', PROBE + u'</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='cnv_')
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                        '--user-data-dir=' + UD, '--virtual-time-budget=12000',
                        '--window-size=1500,1600', '--dump-dom', url],
                       capture_output=True, timeout=200)
    dom = r.stdout.decode('utf-8', 'replace')
    shutil.rmtree(UD, ignore_errors=True)
    m = re.search(r'DBG\|(\{.*?\})</div>', dom)
    if not m:
        print('%-8s no-dbg' % tag); os.remove(pp); continue
    d = json.loads(m.group(1))
    print('%-8s y=%-5s h=%-5s w=%-5s links=%s' % (tag, d.get('y'), d.get('h'),
                                                  d.get('w'), d.get('links')))
    print('         txt = %s' % d.get('txt'))

    # 截图
    UD2 = tempfile.mkdtemp(prefix='cnv2_')
    png = os.path.join(OUT, '%s_full.png' % tag)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--no-sandbox', '--user-data-dir=' + UD2,
                    '--virtual-time-budget=12000',
                    '--window-size=1500,1700', '--screenshot=' + png, url],
                   capture_output=True, timeout=200)
    shutil.rmtree(UD2, ignore_errors=True)
    if os.path.exists(png):
        im = Image.open(png)
        y = int(d.get('y') or 0); h = int(d.get('h') or 200)
        box = (0, max(0, y - 300), im.width, min(im.height, y + h + 260))
        c = im.crop(box)
        c = c.resize((int(c.width * 1.35), int(c.height * 1.35)), Image.LANCZOS)
        dst = os.path.join(OUT, '%s_zoom.png' % tag)
        c.save(dst)
        print('         -> %s %s' % (os.path.basename(dst), c.size))
    os.remove(pp)
