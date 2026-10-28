# -*- coding: utf-8 -*-
"""量浮窗几何 + 子页导航块几何，判断遮挡关系；并出一张「隐藏浮窗」的干净图。"""
import io, os, re, json, shutil, subprocess, tempfile
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(ROOT, '_crops_subpage')
os.makedirs(OUT, exist_ok=True)

JOBS = [('SEG', 'SEG充磁三明治_三种磁场仿真.html', '#calcDock'),
        ('IGV', 'IGV飞碟_三环启动与月球航线.html', None)]

PROBE = u"""
<div id="__dbg" style="position:fixed;left:0;top:0;z-index:99999;background:#fff;
     font:12px monospace;color:#000;padding:2px"></div>
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var o={win:window.innerWidth};
    var sn=document.querySelector('.subnav');
    if(sn){ var r=sn.getBoundingClientRect();
      o.sn={l:Math.round(r.left),t:Math.round(r.top),w:Math.round(r.width),
            h:Math.round(r.height),r:Math.round(r.right)};
      var cs=getComputedStyle(sn); o.snPadR=cs.paddingRight;
      var a=sn.querySelectorAll('a.snlink');
      o.cards=[];
      for(var i=0;i<a.length;i++){var q=a[i].getBoundingClientRect();
        o.cards.push([Math.round(q.left),Math.round(q.right),Math.round(q.top),Math.round(q.height)]);}
    }
    var dk=document.querySelector(%(dk)s);
    if(dk){ var d=dk.getBoundingClientRect();
      var ds=getComputedStyle(dk);
      o.dock={l:Math.round(d.left),t:Math.round(d.top),w:Math.round(d.width),
              h:Math.round(d.height),r:Math.round(d.right),
              pos:ds.position, disp:ds.display, z:ds.zIndex}; }
    document.getElementById('__dbg').textContent='DBG|'+JSON.stringify(o);
  }, 1200);
});
</script>
"""

HIDE_DOCK = u"""<style>#calcDock{display:none!important}</style>"""

for tag, fname, dksel in JOBS:
    src = io.open(os.path.join(ROOT, fname), encoding='utf-8').read()
    # --- 1) 量几何
    pp = os.path.join(ROOT, '_tmp_geo_%s.html' % tag)
    io.open(pp, 'w', encoding='utf-8', newline='').write(
        src.replace(u'</body>', (PROBE % {'dk': repr(dksel) if dksel else "null"}) + u'</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='cgeo_')
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                        '--user-data-dir=' + UD, '--virtual-time-budget=12000',
                        '--window-size=1500,1600', '--dump-dom', url],
                       capture_output=True, timeout=200)
    dom = r.stdout.decode('utf-8', 'replace')
    shutil.rmtree(UD, ignore_errors=True)
    m = re.search(r'DBG\|(\{.*?\})</div>', dom)
    print(u'=== %s' % tag)
    if m:
        d = json.loads(m.group(1))
        print(u'   win=%s  subnav=%s' % (d.get('win'), d.get('sn')))
        print(u'   cards=%s' % d.get('cards'))
        print(u'   dock =%s' % d.get('dock'))
        sn, dk = d.get('sn'), d.get('dock')
        if sn and dk and dk.get('pos') == 'fixed':
            ov = sn['r'] - dk['l']
            print(u'   >> 遮挡宽度 = %d px %s' % (ov, u'(有遮挡!)' if ov > 0 else u'(无遮挡)'))
    else:
        print(u'   no-dbg')
    os.remove(pp)

    # --- 2) 隐藏浮窗后的干净图
    pp2 = os.path.join(ROOT, '_tmp_geo2_%s.html' % tag)
    io.open(pp2, 'w', encoding='utf-8', newline='').write(
        src.replace(u'</head>', HIDE_DOCK + u'</head>').replace(
            u'</body>', (PROBE % {'dk': repr(dksel) if dksel else "null"}) + u'</body>'))
    url2 = 'file:///' + pp2.replace('\\', '/')
    UD2 = tempfile.mkdtemp(prefix='cgeo2_')
    png = os.path.join(OUT, '%snav_clean.png' % tag)
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--no-sandbox', '--user-data-dir=' + UD2,
                    '--virtual-time-budget=12000',
                    '--window-size=1500,1700', '--screenshot=' + png, url2],
                   capture_output=True, timeout=200)
    shutil.rmtree(UD2, ignore_errors=True)
    if os.path.exists(png):
        im = Image.open(png)
        box = (0, 230, im.width, 640)
        c = im.crop(box)
        c = c.resize((int(c.width * 1.5), int(c.height * 1.5)), Image.LANCZOS)
        dst = os.path.join(OUT, '%snav_clean_zoom.png' % tag)
        c.save(dst)
        print(u'   -> %s %s' % (os.path.basename(dst), c.size))
    os.remove(pp2)
