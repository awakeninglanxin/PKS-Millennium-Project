# -*- coding: utf-8 -*-
"""_shot_slk.py —— 截「十一—4 自己拖一下」那一块，并可把 K 拖到指定值再拍

用法：
  py -3.12 _shot_slk.py 1300 1100 0.50      # K=0.50 失锁
  py -3.12 _shot_slk.py 1300 1100 1.20      # K=1.20 锁定（N=4 ⟹ 应出 4 瓣）
  py -3.12 _shot_slk.py 1300 1100 1.20 8    # 再把 N 改成 8 ⟹ 应出 8 瓣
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
TMP = os.path.join(ROOT, '_shot_slk_tmp.html')

INJ = r"""
<style id="__slkinj">
  html,body{overflow:visible!important}
  .hwrap{display:none!important}
  nav.tabs{display:none!important}
  footer.ft{display:none!important}
  #dock{display:none!important}
  body:not(.dock-collapsed) main{padding-right:0!important}
  #main > section.view{display:none!important}
  #main > section#v7{display:block!important}
  #main{padding-top:0!important;margin-top:0!important}
</style>
<script>
(function(){
  function go(){
    var sec=document.getElementById('v7');
    if(!sec) return;
    var hs=[].slice.call(sec.querySelectorAll('h3.sec'));
    var h=hs.filter(function(x){return (x.textContent||'').indexOf('自己拖一下')>=0;})[0];
    if(!h) return;
    var top=h.getBoundingClientRect().top+window.scrollY;
    sec.style.setProperty('margin-top', (-top+8) + 'px', 'important');

    /* 真拖滑杆：改 value + 派发 input，让模块自己的监听器重画（不要直接调内部函数） */
    function setSlk(id, val){
      var e=document.getElementById(id);
      if(!e) return 'no '+id;
      e.value = String(val);
      e.dispatchEvent(new Event('input', {bubbles:true}));
      return e.value;
    }
    setTimeout(function(){
      setSlk('slkK', __K__);
      if(__N__ > 0) setSlk('slkN', __N__);
      document.documentElement.setAttribute('data-slkset', '1');
    }, 500);
  }
  if(document.readyState==='complete') setTimeout(go,600);
  else window.addEventListener('load',function(){setTimeout(go,600);});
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
    H = int(sys.argv[2]) if len(sys.argv) > 2 else 1100
    KV = float(sys.argv[3]) if len(sys.argv) > 3 else 0.50
    NV = int(sys.argv[4]) if len(sys.argv) > 4 else 0

    html = open(SRC, encoding='utf-8').read()
    inj = INJ.replace('__K__', str(KV)).replace('__N__', str(NV))
    with open(TMP, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html.replace('</body>', inj + '</body>'))

    port = free_port()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)

    tag = 'K%.2f' % KV + ('' if NV <= 0 else '_N%d' % NV)
    png = os.path.join(OUT, 'slk_%s_%d.png' % (tag.replace('.', 'p'), W))
    url = 'http://127.0.0.1:%d/_shot_slk_tmp.html' % port
    cmd = [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars',
           '--user-data-dir=' + os.path.join(OUT, 'profS_%d_%s' % (W, tag)),
           '--virtual-time-budget=9000', '--window-size=%d,%d' % (W, H),
           '--screenshot=' + png, url]
    try:
        subprocess.run(cmd, capture_output=True, timeout=200)
    finally:
        httpd.shutdown()
    print(png, os.path.getsize(png) if os.path.exists(png) else 'MISSING')


if __name__ == '__main__':
    main()
