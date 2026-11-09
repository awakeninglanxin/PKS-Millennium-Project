# -*- coding: utf-8 -*-
"""
蛋外鞘 v9.44：右键出图三档底色（透明 / 白 / 暗）

老师 2026-11-05：
  「这个页面我点击右键复制的图片的时候为什么变成了白色底图，
    你需要做成右键有三种不同的选项可保存，有透明栅格，
    有白色底图或者黑色暗色底图。」

根因：主画布 draw() 每帧 ctx.clearRect() ⇒ 位图全透明，屏幕上的底色来自
      #stage 的 CSS 径向渐变。右键「复制图像」拿到的是**透明 PNG**，
      粘到白底文档（Word / 微信 / 聊天窗）里就显示成白底。

做法：接管 #cv 的 contextmenu，出三档：透明 / 白底 / 暗底，各带「复制」「存」。
     合成 = 底色 + drawImage(#cv)，1:1 位图像素，不重采样。

硬规矩：
  · 预检全过才写盘（锚点唯一、旧串清空、新串齐全）
  · 写 .tmp → 复核 → copyfile 覆盖（保 inode，硬链 links=2）
  · 纯 LF
"""
import io, os, shutil, sys

DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(DIR, '..', 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')
SRC = os.path.abspath(SRC)

CSS_ANCHOR = "body.light canvas#cv{background:transparent}"

CSS_ADD = """

/* ===== v9.44 右键出图：三档底色（透明 / 白 / 暗） =====
   主画布只画线，底色来自 #stage 的 CSS 渐变 ⇒ 右键复制得到透明 PNG，
   贴到白底文档里就成了白底。这里把三种底色做成一键可选。
   ★ 配色全走 CSS 变量 ⇒ 双主题自动适配，不写死颜色。 */
#shotM{position:fixed;left:0;top:0;z-index:99999;display:none;width:356px;padding:6px;
  background:var(--panelbg);border:1px solid var(--line2);border-radius:11px;
  box-shadow:0 14px 44px rgba(0,0,0,.55),0 2px 8px rgba(0,0,0,.35);
  font-size:12px;color:var(--ink2);user-select:none;-webkit-user-select:none}
body.light #shotM{box-shadow:0 14px 40px rgba(20,35,60,.18),0 2px 8px rgba(20,35,60,.10)}
#shotM.on{display:block}
#shotM .sh-h{display:flex;align-items:baseline;gap:8px;padding:5px 8px 7px;
  border-bottom:1px solid var(--line)}
#shotM .sh-h b{color:var(--ink);font-weight:600;font-size:12.5px;letter-spacing:.2px}
#shotM .sh-h i{margin-left:auto;font-style:normal;color:var(--ink4);
  font-family:ui-monospace,Consolas,monospace;font-size:11px}
#shotM .sh-row{display:flex;align-items:center;gap:9px;padding:8px;border-radius:8px;
  transition:background .12s}
#shotM .sh-row:hover{background:var(--bg3)}
#shotM .sh-row.cur{background:var(--bg3);box-shadow:inset 0 0 0 1px var(--line2)}
#shotM .sh-sw{flex:none;width:26px;height:19px;border-radius:4px;border:1px solid var(--line2);
  background-color:#fff;
  background-image:linear-gradient(45deg,var(--line2) 25%,transparent 25%,transparent 75%,var(--line2) 75%),
                   linear-gradient(45deg,var(--line2) 25%,transparent 25%,transparent 75%,var(--line2) 75%);
  background-size:8px 8px;background-position:0 0,4px 4px}
#shotM .sh-row[data-bg="white"] .sh-sw{background-image:none;background-color:#fff;border-color:#c9d2e0}
#shotM .sh-row[data-bg="dark"] .sh-sw{background-image:none;border-color:#2a3350;
  background:radial-gradient(ellipse at 50% 45%,#16203c 0%,#05060c 78%)}
#shotM .sh-t{flex:1;min-width:0;line-height:1.35}
#shotM .sh-t b{display:block;font-weight:600;color:var(--ink);font-size:12px}
#shotM .sh-t span{display:block;color:var(--ink4);font-size:10.5px;margin-top:2px}
#shotM .sh-b{flex:none;padding:5px 10px;border-radius:6px;border:1px solid var(--line2);
  background:var(--btna);color:var(--btnt);font-size:11.5px;font-family:inherit;
  cursor:pointer;line-height:1.2;transition:border-color .12s,color .12s}
#shotM .sh-b:hover{border-color:var(--acc);color:var(--acc)}
#shotM .sh-b.ok{border-color:var(--ok);color:var(--ok)}
#shotM .sh-f{padding:7px 8px 3px;margin-top:3px;border-top:1px solid var(--line);
  color:var(--ink5);font-size:10.5px;line-height:1.6}
#shotM .sh-f em{font-style:normal;color:var(--ink4)}
"""

BODY_ADD = """
<!-- ===== v9.44 右键出图菜单（三档底色） =====
     为什么不直接用浏览器原生「复制图像」：主画布 draw() 每帧 clearRect，
     位图是**全透明**的，底色在 #stage 的 CSS 渐变里。原生复制只拿到位图 ⇒
     透明 PNG，贴进白底文档就成了「白底图」。这里把底色一起合成进图。 -->
<div id="shotM" role="menu" aria-label="复制或保存这张图">
  <div class="sh-h"><b>复制 / 保存这张图</b><i id="shSz">—</i></div>

  <div class="sh-row" data-bg="alpha">
    <span class="sh-sw" aria-hidden="true"></span>
    <span class="sh-t"><b>透明背景</b><span>PNG 带 alpha 通道；贴到白底文档里仍显示为白</span></span>
    <button class="sh-b" data-act="copy" type="button">复制</button>
    <button class="sh-b" data-act="save" type="button">存</button>
  </div>

  <div class="sh-row" data-bg="white">
    <span class="sh-sw" aria-hidden="true"></span>
    <span class="sh-t"><b>白色底图</b><span>纯 #ffffff 实底，贴 Word / 论文最保险</span></span>
    <button class="sh-b" data-act="copy" type="button">复制</button>
    <button class="sh-b" data-act="save" type="button">存</button>
  </div>

  <div class="sh-row" data-bg="dark">
    <span class="sh-sw" aria-hidden="true"></span>
    <span class="sh-t"><b>暗色底图</b><span>与屏上一致的径向渐变底（#10162b → #05060c）</span></span>
    <button class="sh-b" data-act="copy" type="button">复制</button>
    <button class="sh-b" data-act="save" type="button">存</button>
  </div>

  <div class="sh-f" id="shNote">只含画布里的几何与丝线；左上 HUD、右下图例、子午剖面是 DOM，不在图内。Esc 关闭。</div>
</div>

<script>
/* ===== v9.44 右键出图（三档底色） =====
   老师 2026-11-05：「右键复制的图片变成了白色底图，要做成三种选项可保存」。
   根因：draw() 每帧 clearRect ⇒ 位图全透明，底色在 CSS 里。
   ⇒ 复制前先铺一层底色再 drawImage，三档只差这一层。
   ★ 判据口径：三档的「线条像素」必须完全重合（同一张 drawImage），
     只允许背景不同 ⇒ audit() 在同一处算 mask 与 IoU（见 __eggShot.audit）。 */
(function(){
  'use strict';
  var cvEl=document.getElementById('cv'), menu=document.getElementById('shotM');
  if(!cvEl||!menu) return;
  var szEl=document.getElementById('shSz'), noteEl=document.getElementById('shNote');
  var NOTE0=noteEl?noteEl.textContent:'';
  var NAME={alpha:'透明背景',white:'白色底图',dark:'暗色底图'};
  var MODES=['alpha','white','dark'];
  var open=false, noteT=0;

  /* 底色：白＝纯实底；暗＝与 #stage 的 --stagerad 同构（中心亮、边缘暗）；
     透明＝什么都不画（canvas 初始即全透明）。 */
  function paintBg(g,w,h,mode){
    if(mode==='white'){ g.fillStyle='#ffffff'; g.fillRect(0,0,w,h); return; }
    if(mode==='dark'){
      var rad=Math.max(w,h)*0.72;
      var rg=g.createRadialGradient(w/2,h*0.45,0,w/2,h*0.45,rad);
      rg.addColorStop(0,'#10162b'); rg.addColorStop(0.70,'#05060c'); rg.addColorStop(1,'#05060c');
      g.fillStyle=rg; g.fillRect(0,0,w,h); return;
    }
  }

  /* 合成：位图像素 1:1 拷贝（cv.width 已是物理像素，不做二次缩放） */
  function mk(mode,withInk){
    var w=Math.max(1,cvEl.width|0), h=Math.max(1,cvEl.height|0);
    var c=document.createElement('canvas'); c.width=w; c.height=h;
    var g=c.getContext('2d');
    paintBg(g,w,h,mode);
    if(withInk!==false) g.drawImage(cvEl,0,0);
    return c;
  }

  function say(msg){
    if(!noteEl) return;
    noteEl.textContent=msg;
    if(noteT) clearTimeout(noteT);
    noteT=setTimeout(function(){ noteEl.textContent=NOTE0; noteT=0; },2600);
  }

  function curBg(){
    return document.body.classList.contains('light')?'white':'dark';
  }

  /* ---------------- 菜单开合 ---------------- */
  function show(x,y){
    var w=cvEl.width|0, h=cvEl.height|0;
    if(szEl) szEl.textContent=(w&&h)?(w+' \\u00d7 '+h):'画布未就绪';
    menu.classList.add('on'); open=true;
    var r=menu.getBoundingClientRect();
    var left=Math.min(x, window.innerWidth-r.width-8);
    var top=Math.min(y, window.innerHeight-r.height-8);
    menu.style.left=Math.max(8,left)+'px';
    menu.style.top=Math.max(8,top)+'px';
    var cur=curBg(), rows=menu.getElementsByClassName('sh-row');
    for(var i=0;i<rows.length;i++)
      rows[i].classList.toggle('cur', rows[i].getAttribute('data-bg')===cur);
  }
  function close(){ if(!open) return; menu.classList.remove('on'); open=false; }

  /* ---------------- 复制 / 保存 ---------------- */
  function copy(mode){
    var c;
    try{ c=mk(mode,true); }catch(err){ say('取图失败：'+(err&&err.message||err)); return; }
    if(navigator.clipboard && window.ClipboardItem && window.isSecureContext){
      /* ClipboardItem 收 Promise<Blob>：write() 仍在手势同步段里被调用，
         不会因为 toBlob 的异步回调丢掉 transient activation。 */
      var p=new Promise(function(res,rej){
        try{ c.toBlob(function(b){ b?res(b):rej(new Error('toBlob 返回空')); },'image/png'); }
        catch(err){ rej(err); }
      });
      navigator.clipboard.write([new ClipboardItem({'image/png':p})])
        .then(function(){ say('已复制到剪贴板 · '+NAME[mode]+' '+c.width+'\\u00d7'+c.height); },
              function(err){
                save(mode);
                say('剪贴板不可用（'+((err&&err.name)||'?')+'），已改为下载');
              });
      return;
    }
    save(mode);
    say('此环境不能写剪贴板，已改为下载');
  }

  function save(mode){
    var c;
    try{ c=mk(mode,true); }catch(err){ say('取图失败：'+(err&&err.message||err)); return; }
    var name='koilon_egg_'+(mode==='alpha'?'transparent':mode)+'_'+c.width+'x'+c.height+'.png';
    try{
      var a=document.createElement('a');
      a.href=c.toDataURL('image/png');
      a.download=name; a.rel='noopener'; a.style.display='none';
      (document.body||document.documentElement).appendChild(a);
      a.click();
      setTimeout(function(){ if(a.parentNode) a.parentNode.removeChild(a); },0);
      say('已保存 '+name);
    }catch(err){
      say('保存失败：'+(err&&err.message||err));
    }
  }

  /* ---------------- 审计：三档只许背景不同 ---------------- */
  /* 返回每档的角落/内圈像素、线条像素计数，以及两两 IoU。
     线条 mask 的取法：|该档图 − 同档纯背景图| > 8 ⇒ 这个采样点是「画上去的」。 */
  function audit(step){
    step=(typeof step==='number'&&step>0)?Math.floor(step):3;
    var w=Math.max(1,cvEl.width|0), h=Math.max(1,cvEl.height|0);
    var mw=Math.ceil(w/step), mh=Math.ceil(h/step);
    var out={step:step,w:w,h:h,m:{},iou:{}};
    var masks={};
    for(var mi=0;mi<MODES.length;mi++){
      var m=MODES[mi];
      var A=mk(m,true).getContext('2d').getImageData(0,0,w,h).data;
      var B=mk(m,false).getContext('2d').getImageData(0,0,w,h).data;
      var mask=new Uint8Array(mw*mh), n=0;
      for(var y=0;y<h;y+=step){
        var row=((y/step)|0)*mw;
        for(var x=0;x<w;x+=step){
          var i=(y*w+x)*4;
          var d=Math.abs(A[i]-B[i]);
          var t=Math.abs(A[i+1]-B[i+1]); if(t>d) d=t;
          t=Math.abs(A[i+2]-B[i+2]); if(t>d) d=t;
          t=Math.abs(A[i+3]-B[i+3]); if(t>d) d=t;
          if(d>8){ mask[row+((x/step)|0)]=1; n++; }
        }
      }
      var ci=((Math.floor(h*0.5)*w)+Math.floor(w*0.5))*4;
      var ii=((Math.floor(h*0.45)*w)+Math.floor(w*0.45))*4;
      out.m[m]={corner:[A[0],A[1],A[2],A[3]],
                inner:[A[ii],A[ii+1],A[ii+2],A[ii+3]],
                center:[A[ci],A[ci+1],A[ci+2],A[ci+3]],
                ink:n, samples:mask.length};
      masks[m]=mask;
    }
    for(var a=0;a<MODES.length;a++) for(var b=a+1;b<MODES.length;b++){
      var X=masks[MODES[a]], Y=masks[MODES[b]], u=0, it=0;
      for(var k=0;k<X.length;k++){ if(X[k]||Y[k])u++; if(X[k]&&Y[k])it++; }
      out.iou[MODES[a]+'_'+MODES[b]]= u? it/u : 0;
    }
    return out;
  }

  /* ---------------- 事件 ---------------- */
  cvEl.addEventListener('contextmenu', function(e){
    e.preventDefault();
    show(e.clientX, e.clientY);
  });
  document.addEventListener('mousedown', function(e){
    if(open && !menu.contains(e.target)) close();
  }, true);
  document.addEventListener('keydown', function(e){
    if(open && (e.key==='Escape'||e.key==='Esc'||e.keyCode===27)) close();
  });
  window.addEventListener('resize', close);
  window.addEventListener('blur', close);
  menu.addEventListener('wheel', function(e){ e.stopPropagation(); }, {passive:true});

  menu.addEventListener('click', function(e){
    var t=e.target;
    while(t && t!==menu && !(t.getAttribute && t.getAttribute('data-act'))) t=t.parentNode;
    if(!t||t===menu) return;
    var act=t.getAttribute('data-act');
    var row=t.parentNode;
    while(row && row!==menu && !(row.getAttribute && row.getAttribute('data-bg'))) row=row.parentNode;
    var mode=(row&&row.getAttribute&&row.getAttribute('data-bg'))||'alpha';
    if(act==='save') save(mode); else copy(mode);
    t.classList.add('ok');
    setTimeout(function(){ t.classList.remove('ok'); },900);
  });

  /* 探针入口：make/bgOnly 只出数据，不碰剪贴板与下载 */
  window.__eggShot={
    open:show, close:close, isOpen:function(){ return open; },
    modes:MODES.slice(0), name:function(m){ return NAME[m]||m; },
    make:function(m){ var c=mk(m,true); return {mode:m,w:c.width,h:c.height,url:c.toDataURL('image/png')}; },
    bgOnly:function(m){ var c=mk(m,false); return {mode:m,w:c.width,h:c.height,url:c.toDataURL('image/png')}; },
    audit:audit, copy:copy, save:save, cur:curBg
  };
})();
</script>
"""


def main():
    s = io.open(SRC, 'r', encoding='utf-8').read()
    n0 = len(s)
    print('SRC %d chars / %d bytes' % (n0, os.path.getsize(SRC)))

    # ---------- 预检 ----------
    assert s.count(CSS_ANCHOR) == 1, ('CSS 锚点不唯一', s.count(CSS_ANCHOR))
    assert s.count('</body>') == 1, ('body 锚点不唯一', s.count('</body>'))
    assert s.count('id="shotM"') == 0, '菜单已存在，别重复插'
    assert s.count('__eggShot') == 0, '接口已存在，别重复插'
    assert s.count('id="shSz"') == 0
    for bad in ['\r\n']:
        assert bad not in s, '源文件含 CRLF，先查行尾'

    # ---------- 组装 ----------
    out = s.replace(CSS_ANCHOR, CSS_ANCHOR + CSS_ADD, 1)
    assert out.count('/* ===== v9.44 右键出图') == 1
    out = out.replace('</body>', BODY_ADD + '</body>', 1)

    # ---------- 复核 ----------
    assert out.count('id="shotM"') == 1
    assert out.count('__eggShot') == 2          # 赋值 + 注释里的名字？
    assert out.count('</body>') == 1
    assert out.count('<script>') == s.count('<script>') + 1
    assert out.count('</script>') == s.count('</script>') + 1
    # 新旧区段拼接顺序：CSS 在原锚点之后、body 之前
    css_at = out.find('/* ===== v9.44 右键出图')
    body_at = out.find('<div id="shotM"')
    assert 0 < css_at < body_at, (css_at, body_at)
    # 原有内容一字未动：把新增块删掉应逐字还原
    red = out.replace(CSS_ADD, '', 1).replace(BODY_ADD, '', 1)
    assert red == s, '回滚不一致：原内容被改了'
    # 菜单 HTML 里三档齐全（CSS 里也有 [data-bg=...] 选择器，故用整行锚点区分）
    for m in ('alpha', 'white', 'dark'):
        tag = '<div class="sh-row" data-bg="%s">' % m
        assert out.count(tag) == 1, (tag, out.count(tag))
    # 关键实现串必须在
    for k in ['ctx.clearRect' if False else 'g.drawImage(cvEl,0,0)',
              "g.fillStyle='#ffffff'", "rg.addColorStop(0,'#10162b')",
              'navigator.clipboard.write', 'a.download=name']:
        assert k in out, k

    io.open('_tmp_shot.html', 'w', encoding='utf-8', newline='\n').write(out)
    chk = io.open('_tmp_shot.html', 'r', encoding='utf-8').read()
    assert chk == out
    print('delta %+d chars, new %d bytes' % (len(out) - n0, len(out.encode('utf-8'))))

    shutil.copyfile('_tmp_shot.html', SRC)
    print('written %d bytes' % os.path.getsize(SRC))


if __name__ == '__main__':
    main()
