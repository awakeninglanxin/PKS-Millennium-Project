# -*- coding: utf-8 -*-
"""真机截图 v2：绝对偏移滚动 + 诊断回写 title"""
import io, os, subprocess, tempfile, shutil, re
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
      var sec=document.getElementById(vid);
      var found=0, top=0;
      if(sec){
        var all=sec.querySelectorAll('b,h3,div,p,span,td,tr');
        for(var i=0;i<all.length;i++){
          var tx=all[i].textContent||'';
          if(tx.indexOf(need)>=0 && all[i].children.length<=1){
            var r=all[i].getBoundingClientRect();
            top=r.top+window.pageYOffset-240;
            found=1; break;
          }
        }
      }
      window.scrollTo(0, top>0?top:0);
      document.title='DBG found='+found+' top='+Math.round(top)+' act='+(sec?sec.className:'none')+' H='+document.body.scrollHeight;
    }, 800);
  }, 800);
});
</script>
"""

PROBES = [('seg_logline.png', 'v12', '⑱ 末尾新增'),
          ('seg_card.png', 'v18', '跨页指引')]

for out, vid, needle in PROBES:
    inject = TMPL % (repr(vid), repr(needle))
    pp = os.path.join(BASE, '_tmp_probe3_%s.html' % out.replace('.png', ''))
    io.open(pp, 'w', encoding='utf-8', newline='').write(src.replace('</body>', inject + '</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='cr4_')
    # 先 dump-dom 取 title
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                        '--user-data-dir=' + UD, '--virtual-time-budget=8000',
                        '--window-size=1500,900', '--dump-dom', url],
                       capture_output=True)
    dom = r.stdout.decode('utf-8', 'replace')
    m = re.search(r'<title>(.*?)</title>', dom, re.S)
    print('%-18s title=%s' % (out, m.group(1) if m else '(none)'))
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--no-sandbox', '--user-data-dir=' + UD,
                    '--virtual-time-budget=8000', '--window-size=1500,900',
                    '--screenshot=' + os.path.join(OUT, out), url], capture_output=True)
    p = os.path.join(OUT, out)
    print('   png %d B' % (os.path.getsize(p) if os.path.exists(p) else 0))
    shutil.rmtree(UD, ignore_errors=True)
