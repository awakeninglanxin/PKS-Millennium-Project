# -*- coding: utf-8 -*-
"""本轮 5 个页面的探针 + 截图（真机 Chrome headless）。

用法：先跑探针拿各视图的真实高度与关键元素 y，再逐屏截图。
"""
import io, os, re, shutil, subprocess, tempfile, json
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(ROOT, '_crops_subpage')
os.makedirs(OUT, exist_ok=True)

# (标签, 文件名, 视图 id 列表)
JOBS = [
    ('SEG',  'SEG充磁三明治_三种磁场仿真.html',       ['v1']),
    ('IGV',  'IGV飞碟_三环启动与月球航线.html',        ['v1']),
    ('CMP',  '飞碟科技横向对比_八体系共性解剖.html',   ['v1', 'v3', 'v5', 'v7']),
    ('GAL',  '飞碟工程图纸集_剖面与3D.html',          ['g0', 'g7']),
    ('WARP', '曲速泡与场推进_WHIP-Kerr-微波波导.html', ['v1', 'v2', 'v6', 'v7', 'v8']),
]

PROBE = u"""
<div id="__dbg" style="position:fixed;left:0;top:0;z-index:99999;background:#fff;
     font:12px monospace;color:#000;padding:2px"></div>
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var vid=%(vid)s;
    var b=document.querySelector('button[data-v="'+vid+'"]') ||
          document.querySelector('button[data-view="'+vid+'"]');
    if(b) b.click();
    setTimeout(function(){
      var o={v:vid, ok:!!b};
      o.bodyH = document.body.scrollHeight;
      o.docW  = document.documentElement.scrollWidth;
      o.winW  = window.innerWidth;
      o.overX = o.docW - o.winW;            /* >0 = 横向溢出 */
      var sec=document.getElementById(vid);
      if(sec){
        o.vis = sec.offsetParent !== null;
        o.secH = Math.round(sec.getBoundingClientRect().height);
        var cv=sec.querySelectorAll('canvas');
        o.canvas = cv.length;
        o.blank = 0;
        for(var i=0;i<cv.length;i++){
          try{
            var c=cv[i], g=c.getContext('2d');
            var d=g.getImageData(0,0,c.width,c.height).data;
            var n=0;
            for(var k=0;k<d.length;k+=4000){ if(d[k+3]>0) n++; }
            if(n<3) o.blank++;
          }catch(e){ o.err=String(e).slice(0,60); }
        }
      }
      o.imgs = document.querySelectorAll('img').length;
      o.brokenImgs = 0;
      var im=document.querySelectorAll('img');
      for(var i=0;i<im.length;i++){ if(im[i].naturalWidth===0) o.brokenImgs++; }
      o.subnav = document.querySelectorAll('.subnav a.snlink').length;
      document.getElementById('__dbg').textContent = 'DBG|'+JSON.stringify(o);
    }, 1100);
  }, 700);
});
</script>
"""

results = []
for tag, fname, vids in JOBS:
    src = io.open(os.path.join(ROOT, fname), encoding='utf-8').read()
    for vid in vids:
        pp = os.path.join(BASE, '_tmp_probe_sp_%s_%s.html' % (tag, vid))
        io.open(pp, 'w', encoding='utf-8', newline='').write(
            src.replace(u'</body>', PROBE % {'vid': repr(vid)} + u'</body>'))
        url = 'file:///' + pp.replace('\\', '/')
        UD = tempfile.mkdtemp(prefix='csp_')
        r = subprocess.run([CHROME, '--headless=new', '--disable-gpu',
                            '--no-sandbox', '--user-data-dir=' + UD,
                            '--virtual-time-budget=12000',
                            '--window-size=1500,1200', '--dump-dom', url],
                           capture_output=True)
        dom = r.stdout.decode('utf-8', 'replace')
        m = re.search(r'DBG\|(\{.*?\})</div>', dom)
        if not m:
            print('%-5s %-4s  no-dbg' % (tag, vid))
            results.append({'tag': tag, 'v': vid, 'err': 'no-dbg'})
            shutil.rmtree(UD, ignore_errors=True)
            continue
        d = json.loads(m.group(1))
        d['tag'] = tag
        results.append(d)
        print('%-5s %-4s  H=%-6s W=%-5s ovX=%-4s secH=%-6s cv=%-3s blank=%-3s '
              'imgs=%-4s broken=%-3s subnav=%s'
              % (tag, vid, d.get('bodyH'), d.get('docW'), d.get('overX'),
                 d.get('secH'), d.get('canvas'), d.get('blank'),
                 d.get('imgs'), d.get('brokenImgs'), d.get('subnav')))
        shutil.rmtree(UD, ignore_errors=True)

io.open(os.path.join(OUT, '_probe.json'), 'w', encoding='utf-8').write(
    json.dumps(results, ensure_ascii=False, indent=1))
print('\nwrote', os.path.join(OUT, '_probe.json'))
