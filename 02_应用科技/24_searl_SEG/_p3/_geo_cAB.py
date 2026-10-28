# -*- coding: utf-8 -*-
"""专查曲速泡页 cAB 画布的真实几何 + 有无 JS 报错。"""
import io, os, re, json, shutil, subprocess, tempfile

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(ROOT, '_crops_subpage')
PAGE = '曲速泡与场推进_WHIP-Kerr-微波波导.html'

PROBE = u"""
<div id="__dbg" style="position:fixed;left:0;top:0;z-index:99999;background:#fff;
     font:12px monospace;color:#000;padding:2px"></div>
<script>
window.__err=[];
window.addEventListener('error', function(e){ window.__err.push(String(e.message)); });
window.addEventListener('load', function(){
  setTimeout(function(){
    var o={dpr:window.devicePixelRatio};
    var b=document.querySelector('button[data-v="v2"]'); if(b) b.click();
    setTimeout(function(){
      var c=document.getElementById('cAB');
      var r=c.getBoundingClientRect();
      o.attr=[c.width,c.height];
      o.client=[c.clientWidth,c.clientHeight];
      o.rect=[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)];
      o.cssH=getComputedStyle(c).height;
      o.styleH=c.style.height;
      /* 抽样看画布是否真有内容：取中间竖线一列的像素 */
      var g=c.getContext('2d'); var d=g.getImageData(0,0,c.width,c.height).data;
      var rows=[], nz=0;
      for(var y=0;y<c.height;y++){
        var hit=0;
        for(var x=0;x<c.width;x+=7){
          var i=(y*c.width+x)*4;
          if(Math.abs(d[i]-242)>6 || Math.abs(d[i+1]-246)>6 || Math.abs(d[i+2]-251)>6) hit++;
        }
        if(hit>2) nz++;
      }
      o.paintedRows=nz;
      o.err=window.__err.slice(0,4);
      document.getElementById('__dbg').textContent='DBG|'+JSON.stringify(o);
    }, 1200);
  }, 600);
});
</script>
"""

src = io.open(os.path.join(ROOT, PAGE), encoding='utf-8').read()
pp = os.path.join(ROOT, '_tmp_geo_cAB.html')
io.open(pp, 'w', encoding='utf-8', newline='').write(src.replace(u'</body>', PROBE + u'</body>'))
url = 'file:///' + pp.replace('\\', '/')
UD = tempfile.mkdtemp(prefix='cab_')
r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--user-data-dir=' + UD, '--virtual-time-budget=14000',
                    '--window-size=1500,1200', '--dump-dom', url],
                   capture_output=True, timeout=200)
shutil.rmtree(UD, ignore_errors=True)
dom = r.stdout.decode('utf-8', 'replace')
m = re.search(r'DBG\|(\{.*?\})</div>', dom, re.S)
print(json.dumps(json.loads(m.group(1)), ensure_ascii=False, indent=1) if m else 'no-dbg')
os.remove(pp)
