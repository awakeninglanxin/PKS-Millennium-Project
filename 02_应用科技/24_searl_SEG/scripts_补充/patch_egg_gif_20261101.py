# -*- coding: utf-8 -*-
"""patch_egg_gif_20261101.py —— 给蛋外鞘页加「一键导出 GIF（一呼吸周期 / <5MB）」

三处改动（每处都断言锚点唯一）：
  ① #bar 里「亮色」后加 <button id="btnGif">
  ② frame() 的 draw() 之后加 if(gifCap) gifCapStep();
  ③ function frame(now){ 之前插入整个 GIF 模块（纯自实现 GIF89a + LZW，零外部依赖）

用法：py -3.12 scripts_补充/patch_egg_gif_20261101.py [--dry]
"""
import sys, os

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
DRY = '--dry' in sys.argv

BTN_OLD = '<button id="themeb" class="gh">亮色</button>'
BTN_NEW = ('<button id="themeb" class="gh">亮色</button>\n'
           '    <button id="btnGif" class="gh" title="把当前动画的**一个呼吸周期**录成 GIF（自动压到 5 MB 以内）">'
           '\U0001f39e 导出 GIF</button>')

FRAME_OLD = "  draw();\n  msDraw=performance.now()-td0;"
FRAME_NEW = "  draw();\n  if(gifCap) gifCapStep();\n  msDraw=performance.now()-td0;"

ANCHOR = "function frame(now){"

MODULE = r"""/* ==================================================================
 * 8d. 一键导出 GIF —— 一个呼吸周期，自动压到 5 MB 以内
 *   纯自实现 GIF89a + LZW（页面必须自包含，不能外链 gif.js）
 *   调色板：216 web-safe + 40 灰阶 = 256 色；最近邻用 15 bit 查找表
 *   体积控制：编码后超 5 MB ⟹「隔帧丢弃 + 延时相加」重编，最多 4 轮
 * ================================================================== */
var gifCap=null,gifCv=null,gifCx=null,gifLut=null,gifPal=null;
var GIF_MAXB=5*1024*1024, GIF_TW=720;

function gifMakePal(){
  var p=new Uint8Array(768),i=0,r,g,b,k,v;
  for(r=0;r<6;r++)for(g=0;g<6;g++)for(b=0;b<6;b++){p[i++]=r*51;p[i++]=g*51;p[i++]=b*51;}
  for(k=0;k<40;k++){v=Math.round(k*255/39);p[i++]=v;p[i++]=v;p[i++]=v;}
  return p;
}
/* 32×32×32 的桶中心 → 最近的调色板索引（一次建表，之后每像素 O(1)） */
function gifMakeLut(p){
  var lut=new Uint8Array(32768),r,g,b,j,dr,dg,db,d,bd,bi,R,G,B;
  for(r=0;r<32;r++)for(g=0;g<32;g++)for(b=0;b<32;b++){
    R=(r<<3)|4;G=(g<<3)|4;B=(b<<3)|4;bd=1e9;bi=0;
    for(j=0;j<256;j++){
      dr=R-p[j*3];dg=G-p[j*3+1];db=B-p[j*3+2];
      d=dr*dr*3+dg*dg*6+db*db;
      if(d<bd){bd=d;bi=j;}
    }
    lut[(r<<10)|(g<<5)|b]=bi;
  }
  return lut;
}
function gifBytes(cap){ return {a:new Uint8Array(cap||1<<18),n:0}; }
function gifNeed(o,k){
  if(o.n+k>o.a.length){
    var b=new Uint8Array(Math.max(o.a.length*2,o.n+k+1024));
    b.set(o.a.subarray(0,o.n));o.a=b;
  }
}
function gifW8(o,v){ gifNeed(o,1);o.a[o.n++]=v&255; }
function gifW16(o,v){ gifNeed(o,2);o.a[o.n++]=v&255;o.a[o.n++]=(v>>8)&255; }
function gifWStr(o,s){ for(var i=0;i<s.length;i++)gifW8(o,s.charCodeAt(i)); }

/* 单帧 LZW（GIF 变体：LSB 优先 + 255 字节子块）。哈希表版，比 Map 快一个量级。 */
function gifLzw(o,idx,n,mcs){
  var clear=1<<mcs,eoi=clear+1;
  var cs=mcs+1,next=eoi+1,maxmax=4096;
  var HS=5003,htab=new Int32Array(HS),codetab=new Int32Array(HS),i;
  for(i=0;i<HS;i++)htab[i]=-1;
  var hshift=0,f;for(f=HS;f<65536;f*=2)hshift++;hshift=8-hshift;
  var acc=0,bits=0,bn=0,blk=new Uint8Array(255);
  function flush(){ if(bn>0){ gifW8(o,bn);gifNeed(o,bn);o.a.set(blk.subarray(0,bn),o.n);o.n+=bn;bn=0; } }
  function byteb(v){ blk[bn++]=v&255; if(bn===255)flush(); }
  function emit(c){ acc|=c<<bits;bits+=cs; while(bits>=8){byteb(acc&255);acc>>=8;bits-=8;} }
  emit(clear);
  var ent=idx[0],c2,k,hi,fcode,disp,hit;
  for(k=1;k<n;k++){
    c2=idx[k];
    fcode=(c2<<12)+ent;
    hi=((c2<<hshift)^ent)%HS;
    if(htab[hi]===fcode){ ent=codetab[hi]; continue; }
    if(htab[hi]>=0){
      disp=HS-hi; if(hi===0)disp=1; hit=false;
      do{
        hi-=disp; if(hi<0)hi+=HS;
        if(htab[hi]===fcode){ ent=codetab[hi]; hit=true; break; }
      }while(htab[hi]>=0);
      if(hit) continue;
    }
    emit(ent); ent=c2;
    if(next<maxmax){
      /* ★ 码长增长必须在「emit 之后、分配之前」判：解码器读完第 k 个码才分配第 k 项，
         比编码器晚一步。写成 next===(1<<cs) 会早一个码换位宽 ⟹ 位流错位、PIL 报
         broken data stream（实测在第 257 码读到 998 > next=512）。 */
      if(next>(1<<cs)-1&&cs<12)cs++;
      codetab[hi]=next; htab[hi]=fcode; next++;
    }else{
      emit(clear);
      for(i=0;i<HS;i++)htab[i]=-1;
      next=eoi+1; cs=mcs+1;
    }
  }
  emit(ent); emit(eoi);
  if(bits>0)byteb(acc&255);
  flush(); gifW8(o,0);
}

function gifBuild(frames,gw,gh,delays){
  var o=gifBytes(1<<19),f;
  if(!gifPal){ gifPal=gifMakePal(); gifLut=gifMakeLut(gifPal); }
  gifWStr(o,'GIF89a');
  gifW16(o,gw); gifW16(o,gh);
  gifW8(o,0xF7);            /* 有全局色表 · 色深 8 · 色表 256 */
  gifW8(o,0); gifW8(o,0);
  gifNeed(o,768); o.a.set(gifPal,o.n); o.n+=768;
  gifW8(o,0x21);gifW8(o,0xFF);gifW8(o,0x0B);
  gifWStr(o,'NETSCAPE2.0');
  gifW8(o,0x03);gifW8(o,0x01);gifW16(o,0);gifW8(o,0);   /* 无限循环 */
  for(f=0;f<frames.length;f++){
    gifW8(o,0x21);gifW8(o,0xF9);gifW8(o,0x04);
    gifW8(o,0x04);                                   /* disposal=1，无透明 */
    gifW16(o,Math.max(2,Math.round(delays[f])));
    gifW8(o,0);gifW8(o,0);
    gifW8(o,0x2C);
    gifW16(o,0);gifW16(o,0);gifW16(o,gw);gifW16(o,gh);gifW8(o,0);
    gifW8(o,8);
    gifLzw(o,frames[f],gw*gh,8);
  }
  gifW8(o,0x3B);
  return o.a.subarray(0,o.n);
}

function gifStart(){
  if(gifCap) return;
  var btn=document.getElementById('btnGif');
  if(!btn) return;
  var T=R.tb||5;
  var c={btn:btn,T:T,nF:Math.max(24,Math.min(90,Math.round(T*15))),
         frames:[],ts:[],t0:tB,last:-1e9,k:0,
         wasP:R.playing,wasB:R.breathing,wasM:R.manual,wasL:R.manualLam};
  /* 一个周期必须真的在呼吸、真的在播 */
  R.playing=true; R.breathing=true; R.manual=false;
  var gw=Math.min(GIF_TW,cv.width);
  gw=Math.max(64,gw-(gw&1));
  var gh=Math.max(64,Math.round(gw*cv.height/cv.width));
  gh-=(gh&1);
  c.gw=gw; c.gh=gh;
  if(!gifCv){
    gifCv=document.createElement('canvas');
    gifCx=gifCv.getContext('2d',{willReadFrequently:true});
  }
  gifCv.width=gw; gifCv.height=gh;
  if(!gifPal){ gifPal=gifMakePal(); gifLut=gifMakeLut(gifPal); }
  c.gap=T/c.nF*0.7;
  gifCap=c;
  btn.textContent='● 录制 0/'+c.nF;
  btn.style.background='#c62828'; btn.style.color='#fff'; btn.style.borderColor='#c62828';
}

function gifCapStep(){
  var c=gifCap; if(!c) return;
  var el=tB-c.t0;
  if(el>=c.T || c.frames.length>=c.nF){ gifFinish(); return; }
  if(el-c.last<c.gap) return;
  gifCv.width=c.gw; gifCv.height=c.gh;
  gifCx.drawImage(cv,0,0,c.gw,c.gh);
  var d=gifCx.getImageData(0,0,c.gw,c.gh).data;
  var p=c.gw*c.gh,idx=new Uint8Array(p),i,q=0;
  for(i=0;i<p;i++){
    idx[i]=gifLut[((d[q]>>3)<<10)|((d[q+1]>>3)<<5)|(d[q+2]>>3)];
    q+=4;
  }
  c.frames.push(idx); c.ts.push(el); c.last=el;
  c.btn.textContent='● 录制 '+c.frames.length+'/'+c.nF;
}

function gifFinish(){
  var c=gifCap; if(!c) return;
  gifCap=null;
  R.playing=c.wasP; R.breathing=c.wasB; R.manual=c.wasM; R.manualLam=c.wasL;
  var n=c.frames.length,i;
  if(n<2){ c.btn.textContent='\U0001f39e 导出 GIF'; return; }
  var dl=[];
  for(i=0;i<n;i++){
    var t1=(i+1<n?c.ts[i+1]:c.T);
    dl.push(Math.max(2,Math.round((t1-c.ts[i])*100)));
  }
  c.btn.textContent='编码中…';
  setTimeout(function(){
    var frames=c.frames,delays=dl,out=null,tryN=0;
    while(tryN<4){
      out=gifBuild(frames,c.gw,c.gh,delays);
      if(out.length<=GIF_MAXB||frames.length<8) break;
      var nf=[],nd=[],j;
      for(j=0;j<frames.length;j+=2){
        nf.push(frames[j]); nd.push(delays[j]+(delays[j+1]||delays[j]));
      }
      frames=nf; delays=nd; tryN++;
    }
    window.__lastGif=out;                     /* 给探针取证用，无副作用 */
    var mb=(out.length/1048576).toFixed(2);
    try{
      var blob=new Blob([out],{type:'image/gif'});
      var url=URL.createObjectURL(blob);
      var a=document.createElement('a');
      a.href=url; a.download='koilon_egg_'+frames.length+'f_'+Date.now()+'.gif';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function(){URL.revokeObjectURL(url);},6000);
    }catch(e){}
    c.btn.textContent='\u2713 '+mb+'MB / '+frames.length+'帧';
    c.btn.style.background=''; c.btn.style.color=''; c.btn.style.borderColor='';
    setTimeout(function(){c.btn.textContent='\U0001f39e 导出 GIF';},6000);
  },40);
}
document.getElementById('btnGif').onclick=gifStart;
window.__eggGif={start:gifStart,build:gifBuild,pal:gifMakePal,lut:gifMakeLut,
                 state:function(){return gifCap;}};

"""


def main():
    b = open(P, 'rb').read()
    t = b.decode('utf-8')

    if 'id="btnGif"' in t:
        print('已打过补丁（幂等，跳过）')
        return 0

    c1 = t.count(BTN_OLD)
    c2 = t.count(FRAME_OLD)
    c3 = t.count(ANCHOR)
    print('锚点计数  btn=%d  frame_draw=%d  frame_def=%d' % (c1, c2, c3))
    assert c1 == 1 and c2 == 1 and c3 == 1, '锚点不唯一，中止'

    t = t.replace(BTN_OLD, BTN_NEW)
    t = t.replace(FRAME_OLD, FRAME_NEW)
    t = t.replace(ANCHOR, MODULE + ANCHOR)

    print('新体量 %d → %d B（+%d）' % (len(b), len(t.encode('utf-8')), len(t.encode('utf-8')) - len(b)))
    if DRY:
        print('--dry：不落盘')
        return 0
    d = t.encode('utf-8')
    f = open(P, 'r+b'); f.seek(0); f.write(d); f.flush(); f.truncate(); f.close()
    b2 = open(P, 'rb').read()
    print('落盘 %d B  LF %d  CRLF %d' % (len(b2), b2.count(b'\n'), b2.count(b'\r\n')))
    s = b2.decode('utf-8')
    for k in ['id="btnGif"', 'if(gifCap) gifCapStep();', 'function gifBuild(', 'window.__eggGif']:
        print('  %-32s %d' % (k, s.count(k)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
