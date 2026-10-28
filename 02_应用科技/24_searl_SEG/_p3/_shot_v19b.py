# -*- coding: utf-8 -*-
import io, os, shutil, subprocess, tempfile
from PIL import Image
ROOT = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG'
CHROME = r'C:/Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(ROOT, '_crops_v19')
os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(ROOT, 'SEG充磁三明治_三种磁场仿真.html')

INJECT = u"""
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var bs = document.querySelectorAll('nav.tabs button');
    for (var i=0;i<bs.length;i++){ if (bs[i].dataset.v === 'v19') bs[i].click(); }
    ['ctrlDock','calcDock','dockOpen','calcTrigger'].forEach(function(id){
      var e = document.getElementById(id); if (e) e.style.display = 'none';
    });
    document.body.classList.add('cd-float');
    window.scrollTo(0, 0);
  }, 1400);
});
</script>
"""

src = io.open(SRC, encoding='utf-8').read()
tmp = os.path.join(ROOT, '_tmp_v19b.html')
io.open(tmp, 'w', encoding='utf-8', newline='').write(src.replace(u'</body>', INJECT + u'</body>'))
ud = tempfile.mkdtemp(prefix='v19b_')
url = 'file:///' + tmp.replace('\\', '/')
png = os.path.join(OUT, 'V19_tall.png')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--enable-unsafe-swiftshader',
                '--no-sandbox', '--hide-scrollbars', '--user-data-dir=' + ud,
                '--virtual-time-budget=18000', '--window-size=1420,5200',
                '--screenshot=' + png, url], capture_output=True, timeout=300)
shutil.rmtree(ud, ignore_errors=True)
try: os.remove(tmp)
except Exception: pass

if os.path.exists(png):
    im = Image.open(png)
    print('tall =', im.size)
    # 切成 3 段便于逐段真看
    H = im.height
    for i in range(3):
        a = int(H*i/3); b = int(H*(i+1)/3)
        c = im.crop((0, a, im.width, b))
        c.save(os.path.join(OUT, 'V19_s%d.png' % (i+1)))
        print('   seg%d ->' % (i+1), c.size)
else:
    print('!! 无截图')
