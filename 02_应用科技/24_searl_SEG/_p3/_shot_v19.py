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
    /* 用按钮点击切到 v19，等价于用户操作 */
    var bs = document.querySelectorAll('nav.tabs button');
    for (var i=0;i<bs.length;i++){ if (bs[i].dataset.v === 'v19') bs[i].click(); }
    /* 隐藏右侧浮窗，避免遮挡 */
    var cd = document.getElementById('ctrlDock'); if (cd) cd.style.display = 'none';
    var dk = document.getElementById('calcDock'); if (dk) dk.style.display = 'none';
    var bo = document.getElementById('dockOpen'); if (bo) bo.style.display = 'none';
    document.body.classList.add('cd-float');
    window.scrollTo(0, 0);
  }, 1500);
});
</script>
"""

src = io.open(SRC, encoding='utf-8').read()
tmp = os.path.join(ROOT, '_tmp_shotv19.html')
io.open(tmp, 'w', encoding='utf-8', newline='').write(src.replace(u'</body>', INJECT + u'</body>'))
ud = tempfile.mkdtemp(prefix='v19_')
url = 'file:///' + tmp.replace('\\', '/')
png = os.path.join(OUT, 'V19_full.png')
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--enable-unsafe-swiftshader',
                '--no-sandbox', '--hide-scrollbars', '--user-data-dir=' + ud,
                '--virtual-time-budget=16000', '--window-size=1500,1050',
                '--screenshot=' + png, url], capture_output=True, timeout=300)
shutil.rmtree(ud, ignore_errors=True)
try: os.remove(tmp)
except Exception: pass

if os.path.exists(png):
    im = Image.open(png)
    print('full =', im.size)
    im.save(os.path.join(OUT, 'V19_p1.png'))
    print('saved V19_p1.png', im.size)
else:
    print('!! 无截图')
