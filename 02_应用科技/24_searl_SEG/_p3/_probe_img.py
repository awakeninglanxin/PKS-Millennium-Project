# -*- coding: utf-8 -*-
"""图片完整性真机核验：临时副本必须落在「项目根目录」，否则相对路径全废。"""
import io, os, json, re, shutil, subprocess, tempfile

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

JOBS = [
    ('SEG',  'SEG充磁三明治_三种磁场仿真.html'),
    ('IGV',  'IGV飞碟_三环启动与月球航线.html'),
    ('CMP',  '飞碟科技横向对比_八体系共性解剖.html'),
    ('GAL',  '飞碟工程图纸集_剖面与3D.html'),
    ('WARP', '曲速泡与场推进_WHIP-Kerr-微波波导.html'),
]

PROBE = u"""
<div id="__dbg" style="position:fixed;left:0;top:0;z-index:99999;background:#fff;
     font:12px monospace;color:#000;padding:2px"></div>
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var im=document.querySelectorAll('img'), bad=[], n=im.length;
    for(var i=0;i<n;i++){
      if(im[i].naturalWidth===0) bad.push(im[i].getAttribute('src'));
    }
    var o={n:n, bad:bad.length, sample:bad.slice(0,6), src0:(im[0]?im[0].getAttribute('src'):null)};
    document.getElementById('__dbg').textContent='DBG|'+JSON.stringify(o);
  }, 1600);
});
</script>
"""

for tag, fname in JOBS:
    src = io.open(os.path.join(ROOT, fname), encoding='utf-8').read()
    pp = os.path.join(ROOT, '_tmp_probe_img_%s.html' % tag)   # ← 关键：写在根目录
    io.open(pp, 'w', encoding='utf-8', newline='').write(
        src.replace(u'</body>', PROBE + u'</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='cim_')
    try:
        r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                            '--user-data-dir=' + UD, '--virtual-time-budget=14000',
                            '--window-size=1500,1200', '--dump-dom', url],
                           capture_output=True, timeout=180)
        dom = r.stdout.decode('utf-8', 'replace')
        m = re.search(r'DBG\|(\{.*?\})', dom)
        if m:
            d = json.loads(m.group(1))
            print('%-5s imgs=%-4s broken=%-4s  src0=%s' % (tag, d['n'], d['bad'], d['src0']))
            for s in d['sample']:
                print('        ! %s' % s)
        else:
            print('%-5s no-dbg' % tag)
    except Exception as e:
        print('%-5s ERR %s' % (tag, e))
    finally:
        shutil.rmtree(UD, ignore_errors=True)
        if os.path.exists(pp):
            os.remove(pp)
