# -*- coding: utf-8 -*-
"""_shot_v7_selflock.py —— 把 Ⅵ 页第十一节滚到视口顶并截图（分段看）

用法：py -3.12 scripts_补充/_shot_v7_selflock.py 1300 1580 0
      参数 = 宽 高 第几屏（0 起，每屏高度 H）
"""
import functools
import http.server
import os
import socket
import socketserver
import subprocess
import sys
import threading
import time

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
SRC = os.path.join(ROOT, 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html')
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OUT = r"C:/tmp/_shotv7"
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(ROOT, '_shot_v7_tmp.html')

INJ = r"""
<style id="__shotinj">
  /* 只留 #v7，顶栏/页签/页脚/右侧面板全撤掉 ⟹ 它的内容从 y=0 开始，
     再用负 margin 分屏，比 scrollTo 稳（scrollTo 会被 body 高度夹住，滚过头就是空白页）。 */
  html,body{overflow:visible!important}
  .hwrap{display:none!important}
  nav.tabs{display:none!important}
  footer.ft{display:none!important}
  #dock{display:none!important}
  body:not(.dock-collapsed) main{padding-right:0!important}
  #main > section.view{display:none!important}
  #main > section#v7{display:block!important;margin-top:-__SHIFT__px!important}
  #main{padding-top:0!important;margin-top:0!important}
</style>
<script>
(function(){
  function align(){
    var sec=document.getElementById('v7');
    if(!sec) return;
    var hs=[].slice.call(sec.querySelectorAll('h3.sec'));
    var h=hs.filter(function(x){return (x.textContent||'').indexOf('把 φ_n 换成变量')>=0;})[0];
    if(!h) return;
    var top=h.getBoundingClientRect().top+window.scrollY;
    /* CSS 里那条 margin-top 带 !important，内联必须也带 !important 才压得住 */
    /* 要把「标题下方 __TOP__ 处」那一行顶到视口顶，就得整块再上移 __TOP__（符号别反） */
    sec.style.setProperty('margin-top', (-(top + __TOP__)) + 'px', 'important');
  }
  if(document.readyState==='complete') setTimeout(align,700);
  else window.addEventListener('load',function(){setTimeout(align,700);});
})();
</script>
"""


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def main():
    W = int(sys.argv[1]) if len(sys.argv) > 1 else 1300
    H = int(sys.argv[2]) if len(sys.argv) > 2 else 1580
    SEG = int(sys.argv[3]) if len(sys.argv) > 3 else 0

    html = open(SRC, encoding='utf-8').read()
    inj = INJ.replace('__SHIFT__', '0').replace('__TOP__', str(SEG * H))
    with open(TMP, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html.replace('</body>', inj + '</body>'))

    port = free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    png = os.path.join(OUT, 'v7_s%d_%d.png' % (SEG, W))
    url = 'http://127.0.0.1:%d/_shot_v7_tmp.html' % port
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
           '--user-data-dir=' + os.path.join(OUT, 'prof%d_%d' % (W, SEG)),
           '--virtual-time-budget=6000', '--window-size=%d,%d' % (W, H),
           '--screenshot=' + png, url]
    try:
        subprocess.run(cmd, capture_output=True, timeout=180)
    finally:
        httpd.shutdown()
    print(png, os.path.getsize(png) if os.path.exists(png) else 'MISSING')


if __name__ == '__main__':
    main()
