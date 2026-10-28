# -*- coding: utf-8 -*-
"""真机截图（按视图分别定位）"""
import io, os, subprocess, tempfile, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(BASE, '_crops_fix')
SEG = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')
src = io.open(SEG, encoding='utf-8').read()

# (输出名, 视图 id, 定位文本)
PROBES = [
    ('seg_logline.png', 'v12', '⑱ 末尾新增'),
    ('seg_card.png',    'v18', '跨页指引'),
]

TMPL = """
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var btns=document.querySelectorAll('nav button');
    for (var i=0;i<btns.length;i++){
      if(btns[i].getAttribute('data-v')===%s){ btns[i].click(); }
    }
    setTimeout(function(){
      var need=%s;
      var sec=document.getElementById(%s);
      var all=sec?sec.querySelectorAll('b,h3,div,p,span,td,tr'):[];
      for (var i=0;i<all.length;i++){
        var tx=all[i].textContent||'';
        if(tx.indexOf(need)>=0 && all[i].children.length<=1){
          var r=all[i].getBoundingClientRect();
          window.scrollBy(0, r.top-260);
          break;
        }
      }
    }, 700);
  }, 700);
});
</script>
"""

for out, vid, needle in PROBES:
    inject = TMPL % (repr(vid), repr(needle), repr(vid))
    pp = os.path.join(BASE, '_tmp_probe2_%s.html' % out.replace('.png', ''))
    io.open(pp, 'w', encoding='utf-8', newline='').write(src.replace('</body>', inject + '</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='cr3_')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--no-sandbox', '--user-data-dir=' + UD,
                    '--virtual-time-budget=8000', '--window-size=1500,900',
                    '--screenshot=' + os.path.join(OUT, out), url], capture_output=True)
    p = os.path.join(OUT, out)
    print('%-20s %s %d B' % (out, 'OK' if os.path.exists(p) else 'FAIL',
                             os.path.getsize(p) if os.path.exists(p) else 0))
    shutil.rmtree(UD, ignore_errors=True)
