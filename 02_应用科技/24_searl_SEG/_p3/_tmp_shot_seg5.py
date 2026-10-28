# -*- coding: utf-8 -*-
"""真机截图 v3：每次独立 profile"""
import io, os, subprocess, tempfile, shutil
BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(BASE, '_crops_fix')
SEG = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')
src = io.open(SEG, encoding='utf-8').read()

TMPL = """
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var vid=%s, need=%s;
    var b=document.querySelector('button[data-v="'+vid+'"]');
    if(b) b.click();
    setTimeout(function(){
      var sec=document.getElementById(vid), top=0;
      if(sec){
        var all=sec.querySelectorAll('b,h3,div,p,span,td,tr');
        for(var i=0;i<all.length;i++){
          var tx=all[i].textContent||'';
          if(tx.indexOf(need)>=0 && all[i].children.length<=1){
            top=all[i].getBoundingClientRect().top+window.pageYOffset-240; break;
          }
        }
      }
      window.scrollTo(0, top>0?top:0);
    }, 800);
  }, 800);
});
</script>
"""

for out, vid, needle in [('seg_logline.png', 'v12', '⑱ 末尾新增'),
                         ('seg_card.png', 'v18', '跨页指引')]:
    inject = TMPL % (repr(vid), repr(needle))
    pp = os.path.join(BASE, '_tmp_probe4_%s.html' % out.replace('.png', ''))
    io.open(pp, 'w', encoding='utf-8', newline='').write(src.replace('</body>', inject + '</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='cr5_')
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--no-sandbox', '--user-data-dir=' + UD,
                    '--virtual-time-budget=9000', '--window-size=1500,900',
                    '--screenshot=' + os.path.join(OUT, out), url], capture_output=True)
    p = os.path.join(OUT, out)
    print('%-18s %d B' % (out, os.path.getsize(p) if os.path.exists(p) else -1))
    shutil.rmtree(UD, ignore_errors=True)
