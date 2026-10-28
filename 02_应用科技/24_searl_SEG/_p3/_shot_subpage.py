# -*- coding: utf-8 -*-
"""逐屏截图：按探针回写的视图高度，把每个视图整屏截下（最高 30000px 分段）。"""
import io, os, json, re, shutil, subprocess, tempfile
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
OUT = os.path.join(ROOT, '_crops_subpage')
os.makedirs(OUT, exist_ok=True)

FILES = {
    'SEG':  'SEG充磁三明治_三种磁场仿真.html',
    'IGV':  'IGV飞碟_三环启动与月球航线.html',
    'CMP':  '飞碟科技横向对比_八体系共性解剖.html',
    'GAL':  '飞碟工程图纸集_剖面与3D.html',
    'WARP': '曲速泡与场推进_WHIP-Kerr-微波波导.html',
}

# 只截「当前激活视图」那一屏：注入脚本点到目标视图，再缩到该视图高度
SHOT = u"""
<script>
window.addEventListener('load', function(){
  setTimeout(function(){
    var vid=%(vid)s;
    var b=document.querySelector('button[data-v="'+vid+'"]') ||
          document.querySelector('button[data-view="'+vid+'"]');
    if(b) b.click();
    setTimeout(function(){
      /* 隐藏别的视图，把目标视图拉到最上，方便整屏截 */
      var secs=document.querySelectorAll('section.view');
      for(var i=0;i<secs.length;i++){
        if(secs[i].id!==vid) secs[i].style.display='none';
      }
      var m=document.querySelector('main');
      if(m) m.style.padding='0';
      var h=document.querySelector('header');
      if(h) h.style.display='none';
      window.scrollTo(0,0);
    }, 900);
  }, 500);
});
</script>
"""


def shot(tag, vid, h):
    fname = FILES[tag]
    src = io.open(os.path.join(ROOT, fname), encoding='utf-8').read()
    # ★ 临时副本必须落在项目根目录，否则 img 的相对路径（如 相关图片/_thumb/…）全废
    pp = os.path.join(ROOT, '_tmp_shot_sp_%s_%s.html' % (tag, vid))
    io.open(pp, 'w', encoding='utf-8', newline='').write(
        src.replace(u'</body>', SHOT % {'vid': repr(vid)} + u'</body>'))
    url = 'file:///' + pp.replace('\\', '/')
    UD = tempfile.mkdtemp(prefix='csh_')
    png = os.path.join(OUT, '%s_%s.png' % (tag, vid))
    vh = int(min(max(h + 60, 400), 30000))
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                    '--no-sandbox', '--user-data-dir=' + UD,
                    '--virtual-time-budget=14000',
                    '--window-size=1500,%d' % vh,
                    '--screenshot=' + png, url],
                   capture_output=True, timeout=200)
    shutil.rmtree(UD, ignore_errors=True)
    if os.path.exists(pp):
        os.remove(pp)
    if not os.path.exists(png):
        print('  %-5s %-4s FAIL' % (tag, vid))
        return None
    im = Image.open(png)
    print('  %-5s %-4s %s' % (tag, vid, im.size))
    return png


def main():
    probe = os.path.join(OUT, '_probe.json')
    data = json.loads(io.open(probe, encoding='utf-8').read())
    for d in data:
        tag, vid = d.get('tag'), d.get('v')
        if not tag or not vid:
            continue
        h = d.get('secH') or d.get('bodyH') or 1200
        shot(tag, vid, h)


if __name__ == '__main__':
    main()
