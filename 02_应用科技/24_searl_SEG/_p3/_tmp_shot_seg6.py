# -*- coding: utf-8 -*-
"""超高视口全页截图 + 探针回写目标 y，再裁切"""
import io, os, subprocess, tempfile, shutil, re
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(BASE, '_crops_fix')
SEG = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')
src = io.open(SEG, encoding='utf-8').read()

TMPL = """
<div id="__dbg" style="position:fixed;left:0;top:0;z-index:99999;background:#fff;font:12px monospace;color:#000;padding:2px"></div>
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var vid=%s, need=%s;
    var b=document.querySelector('button[data-v="'+vid+'"]'); if(b) b.click();
    setTimeout(function(){
      var sec=document.getElementById(vid), y=-1, cnt=0;
      if(sec){
        var all=sec.querySelectorAll('b,h3,div,p,span,td,tr');
        for(var i=0;i<all.length;i++){
          var tx=all[i].textContent||'';
          if(tx.indexOf(need)>=0 && all[i].children.length<=1){
            y=Math.round(all[i].getBoundingClientRect().top+window.pageYOffset); cnt++; break;
          }
        }
      }
      document.getElementById('__dbg').textContent='DBG|y='+y+'|cnt='+cnt+'|H='+document.body.scrollHeight;
    }, 900);
  }, 900);
});
</script>
"""

jobs = [('v12', '⑱ 末尾新增', 'y_v12.txt'),
        ('v18', '跨页指引',   'y_v18.txt')]

for vid, needle, yf in jobs:
    inject = TMPL % (repr(vid), repr(needle))
    pp = os.path.join(BASE, '_tmp_probe5_%s.html' % vid)
    io.open(pp, 'w', encoding='utf-8', newline='').write(src.replace('</body>', inject + '</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='cr6_')
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                        '--user-data-dir=' + UD, '--virtual-time-budget=10000',
                        '--window-size=1500,1200', '--dump-dom', url], capture_output=True)
    dom = r.stdout.decode('utf-8', 'replace')
    m = re.search(r'DBG\|y=(-?\d+)\|cnt=(\d+)\|H=(\d+)', dom)
    print(vid, m.group(0) if m else 'no-dbg')
    if not m:
        shutil.rmtree(UD, ignore_errors=True); continue
    y = int(m.group(1)); H = int(m.group(3))
    shutil.rmtree(UD, ignore_errors=True)

    # 全页超高清截图（视口高度 = H+200）
    UD2 = tempfile.mkdtemp(prefix='cr7_')
    png = os.path.join(OUT, 'full_%s.png' % vid)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--no-sandbox', '--user-data-dir=' + UD2,
                    '--virtual-time-budget=10000',
                    '--window-size=1500,%d' % min(H + 200, 30000),
                    '--screenshot=' + png, url], capture_output=True)
    shutil.rmtree(UD2, ignore_errors=True)
    if not os.path.exists(png):
        print('  screenshot FAIL'); continue
    im = Image.open(png)
    print('  full png =', im.size)
    box = (0, max(0, y - 320), im.width, min(im.height, y + 420))
    c = im.crop(box)
    c = c.resize((int(c.width * 1.6), int(c.height * 1.6)), Image.LANCZOS)
    dst = os.path.join(OUT, 'zoom_%s.png' % vid)
    c.save(dst)
    print('  -> %s %s' % (os.path.basename(dst), c.size))
