# -*- coding: utf-8 -*-
"""真机截图：IGV 导航条 + Ⅺ 画布打5记 + SEG v3.57 日志/跨页卡
用法: python _tmp_shot_fix.py
"""
import io, os, re, subprocess, tempfile, shutil, sys

BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(BASE, '_crops_fix')
os.makedirs(OUT, exist_ok=True)

IGV = os.path.join(BASE, 'IGV飞碟_三环启动与月球航线.html')
SEG = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')

# ---- 构造探针页：IGV 激活 v11 并打 5 记 ----
igv_src = io.open(IGV, encoding='utf-8').read()
inject_igv = """
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    // 激活 v11
    var btns = document.querySelectorAll('nav button');
    for (var i=0;i<btns.length;i++){
      if (btns[i].getAttribute('data-v')==='v11'){ btns[i].click(); }
    }
    // 打 5 记
    var seq=[0,180,0,180,0];
    var fire=document.getElementById('hamFire');
    var phi=document.getElementById('sHamPhi');
    for (var k=0;k<seq.length;k++){
      phi.value=seq[k];
      phi.dispatchEvent(new Event('input',{bubbles:true}));
      fire.click();
    }
    document.title = 'PROBE_READY';
  }, 900);
});
</script>
"""
probe_igv = os.path.join(BASE, '_tmp_probe_igv.html')
io.open(probe_igv, 'w', encoding='utf-8', newline='').write(
    igv_src.replace('</body>', inject_igv + '</body>'))

# ---- SEG：跳 v18 并滚到 v3.57 日志 ----
seg_src = io.open(SEG, encoding='utf-8').read()
inject_seg = """
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var btns = document.querySelectorAll('nav button');
    for (var i=0;i<btns.length;i++){
      if (btns[i].getAttribute('data-v')==='v18'){ btns[i].click(); }
    }
    setTimeout(function(){
      var all=document.querySelectorAll('b, div, p, br, li');
      for (var i=0;i<all.length;i++){
        if (all[i].textContent && all[i].textContent.indexOf('v3.57')>=0 && all[i].tagName==='B'){
          all[i].scrollIntoView({block:'center'});
          break;
        }
      }
      document.title='PROBE_READY';
    }, 500);
  }, 800);
});
</script>
"""
probe_seg = os.path.join(BASE, '_tmp_probe_seg.html')
io.open(probe_seg, 'w', encoding='utf-8', newline='').write(
    seg_src.replace('</body>', inject_seg + '</body>'))

probe_igv_url = 'file:///' + probe_igv.replace('\\', '/')
probe_seg_url = 'file:///' + probe_seg.replace('\\', '/')

UD = tempfile.mkdtemp(prefix='cr_shot_')

def shot(url, out, size='1500,1100', extra=None):
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
           '--allow-file-access-from-files', '--no-sandbox',
           '--user-data-dir=' + UD, '--virtual-time-budget=8000',
           '--window-size=' + size]
    if extra:
        cmd += extra
    cmd += ['--screenshot=' + out, url]
    r = subprocess.run(cmd, capture_output=True)
    ok = os.path.exists(out)
    print('  %-28s %s %s' % (os.path.basename(out), 'OK' if ok else 'FAIL',
                             ('%d B' % os.path.getsize(out)) if ok else r.stderr.decode('utf-8', 'replace')[:200]))
    return ok

print('== IGV ==')
shot(probe_igv_url, os.path.join(OUT, 'igv_nav.png'), '1500,420')
shot(probe_igv_url, os.path.join(OUT, 'igv_v11_full.png'), '1500,6000')
print('== SEG ==')
shot(probe_seg_url, os.path.join(OUT, 'seg_v357_log.png'), '1500,1100')

shutil.rmtree(UD, ignore_errors=True)
print('done ->', OUT)
