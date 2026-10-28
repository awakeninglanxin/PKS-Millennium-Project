# -*- coding: utf-8 -*-
"""真机截图：SEG 页 v3.57 日志行 + 跨页指引卡（按文本定位滚动）"""
import io, os, subprocess, tempfile, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(BASE, '_crops_fix')
os.makedirs(OUT, exist_ok=True)
SEG = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')
src = io.open(SEG, encoding='utf-8').read()

PROBES = {
    'seg_logline.png': "⑱ 末尾新增",
    'seg_card.png': "跨页指引 ·",
    'seg_card2.png': "Z 字游走的要素",
}

for out, needle in PROBES.items():
    inject = """
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var btns=document.querySelectorAll('nav button');
    for (var i=0;i<btns.length;i++){ if(btns[i].getAttribute('data-v')==='v12'||btns[i].getAttribute('data-v')==='v18'){ btns[i].click(); } }
    setTimeout(function(){
      var need = %s;
      var all=document.querySelectorAll('b,h3,div,p,span,td');
      for (var i=0;i<all.length;i++){
        var tx = all[i].textContent || '';
        if (tx.indexOf(need) >= 0 && all[i].children.length <= 1){
          all[i].scrollIntoView({block:'center'});
          break;
        }
      }
    }, 600);
  }, 700);
});
</script>
""" % repr(needle).replace('"', "'")

    pp = os.path.join(BASE, '_tmp_probe_%s.html' % out.replace('.png', ''))
    io.open(pp, 'w', encoding='utf-8', newline='').write(src.replace('</body>', inject + '</body>'))
    url = 'file:///' + pp.replace('\\', '/')

    UD = tempfile.mkdtemp(prefix='cr2_')
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                        '--no-sandbox', '--user-data-dir=' + UD,
                        '--virtual-time-budget=7000', '--window-size=1500,1000',
                        '--screenshot=' + os.path.join(OUT, out), url], capture_output=True)
    p = os.path.join(OUT, out)
    print('%-20s %s %s' % (out, 'OK' if os.path.exists(p) else 'FAIL',
                           ('%d B' % os.path.getsize(p)) if os.path.exists(p) else ''))
    shutil.rmtree(UD, ignore_errors=True)
