# -*- coding: utf-8 -*-
"""补丁174：红线处新增「一键导出 3D 文件」浮窗（师示 2026-12-12 10:28）。
  OBJ / STL(二进制) / DXF(多视图工程图) 可选；范围 上盘/下盘/双盘。
  数据源 = grpUp/grpDn 的 BufferGeometry（所见即所得），归一化坐标 × Dmm/2 → mm。
  纯本地 Blob 下载，无 fetch/外链（SOUL A15 多人隔离）；DWG 闭源故用 DXF 等价。
唯一源：_gen_egd_page.py，三处 rep(CSS/DOM/JS) 插在写 OUT 之前。"""
import io
P = '_gen_egd_page.py'
gen = io.open(P, encoding='utf-8').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if gen.count(MARK) != 1:
    raise SystemExit('[p174 写OUT锚点失败]')
if '_P174_CSS' in gen:
    raise SystemExit('[p174 已注入]')

# ---------- CSS ----------
CSS = r'''
/* ★ 补丁174：3D 导出浮窗（红线处，舞台左下） */
.expbox{position:absolute;left:10px;bottom:10px;z-index:5;width:308px;
 background:rgba(255,255,255,.96);border:1px solid #cfd6e0;border-left:3px solid #1c7a3e;
 border-radius:7px;box-shadow:0 3px 12px rgba(30,45,70,.13);font-size:11.4px;color:#41505f}
.expbox .exhead{display:flex;align-items:center;gap:6px;padding:3px 8px;cursor:pointer;
 border-bottom:1px solid #eef1f6;user-select:none}
.expbox .exhead:hover{background:#f2f7ff}
.expbox .ext{font-weight:700;color:#14663a}
.expbox .exsub{font-weight:400;color:#8b97a6;font-size:10.4px}
.expbox .exbody{padding:5px 8px 6px}
.expbox.collapsed .exbody{display:none}
.expbox.collapsed{width:auto;min-width:96px}
.expbox .exrow{display:flex;align-items:center;gap:5px;margin:2px 0}
.expbox .exrow .exlbl{min-width:34px;color:#7d8a98}
.expbox .exseg{display:inline-flex;gap:3px;flex-wrap:wrap}
.expbox .exseg button{border:1px solid #c9dcf5;background:#fff;color:#2f6fb5;border-radius:5px;
 font-size:11px;padding:2px 7px;cursor:pointer;font-family:inherit}
.expbox .exseg button:hover{background:#eaf2ff}
.expbox .exseg button.on{background:#14663a;border-color:#14663a;color:#fff}
.expbox .exgo{margin-top:4px;width:100%;border:1px solid #14663a;background:#14663a;color:#fff;
 border-radius:5px;font-size:11.6px;padding:4px 0;cursor:pointer;font-weight:600;font-family:inherit}
.expbox .exgo:hover{background:#0f5330}
.expbox .exstat{margin-top:3px;color:#8b97a6;font-size:10.3px;min-height:13px}
@media (max-width:780px){.expbox{width:236px}}

'''

# ---------- DOM ----------
DOM_OLD = '<div class="costbox" id="costBox"></div>'
DOM_NEW = '''<div class="costbox" id="costBox"></div>
    <div class="expbox" id="expBox">
      <div class="exhead" id="expHead"><span class="ext">⬇ 导出 3D 文件</span><span class="exsub">obj / stl / dxf</span></div>
      <div class="exbody">
        <div class="exrow"><span class="exlbl">格式</span><span class="exseg" id="expFmt">
          <button type="button" data-f="obj" class="on">OBJ</button>
          <button type="button" data-f="stl">STL</button>
          <button type="button" data-f="dxf">DXF 工程图</button>
        </span></div>
        <div class="exrow"><span class="exlbl">范围</span><span class="exseg" id="expScope">
          <button type="button" data-s="both" class="on">双盘</button>
          <button type="button" data-s="up">上盘</button>
          <button type="button" data-s="dn">下盘</button>
        </span></div>
        <button type="button" class="exgo" id="expGo">一键导出</button>
        <div class="exstat" id="expStat">就绪 · 尺寸 mm（D=<span class="exd">—</span>）</div>
      </div>
    </div>'''

# ---------- JS ----------
JS = r'''
/* ===== 补丁174：一键导出 OBJ / STL / DXF（纯本地 Blob，无网络） =====
   数据源 = 渲染网格 grpUp/grpDn 的 BufferGeometry（所见即所得）；
   归一化坐标 × (P.Dmm/2) → mm；Y 为对称轴（与场景一致，不换轴）。 */
(function(){
  var box = document.getElementById('expBox');
  if (!box) return;
  var fmt = 'obj', scope = 'both';
  var stat = document.getElementById('expStat');
  function setStat(t){ if (stat) stat.textContent = t; }
  function dmm(){ return (typeof P !== 'undefined' && P.Dmm) ? P.Dmm : 180; }
  function updD(){ var e = box.querySelector('.exd'); if (e) e.textContent = dmm().toFixed(0); }
  updD();

  /* 折叠（状态存 class，innerHTML 不重建） */
  var head = document.getElementById('expHead');
  if (head) head.addEventListener('click', function(){ box.classList.toggle('collapsed'); });

  var fseg = document.getElementById('expFmt'), sseg = document.getElementById('expScope');
  if (fseg) fseg.addEventListener('click', function(ev){
    var b = ev.target && ev.target.closest ? ev.target.closest('button') : null; if (!b) return;
    fmt = b.getAttribute('data-f');
    var bs = fseg.getElementsByTagName('button');
    for (var i=0;i<bs.length;i++) bs[i].className = (bs[i]===b)?'on':'';
    setStat('格式 ' + fmt.toUpperCase() + ' · 就绪');
  });
  if (sseg) sseg.addEventListener('click', function(ev){
    var b = ev.target && ev.target.closest ? ev.target.closest('button') : null; if (!b) return;
    scope = b.getAttribute('data-s');
    var bs = sseg.getElementsByTagName('button');
    for (var i=0;i<bs.length;i++) bs[i].className = (bs[i]===b)?'on':'';
    setStat('范围 ' + b.textContent + ' · 就绪');
  });

  /* 取目标盘的几何：直接读渲染顶点，不重算公式 */
  function collect(){
    var groups = [];
    if (scope==='both' || scope==='up') groups.push({name:'上盘', g:grpUp});
    if (scope==='both' || scope==='dn') groups.push({name:'下盘', g:grpDn});
    var R = dmm()/2, out = [];
    groups.forEach(function(o){
      var g = o.g, verts=[], tris=[];
      for (var c=0;c<g.children.length;c++){
        var mesh=g.children[c];
        if (!mesh.geometry || !mesh.geometry.attributes || !mesh.geometry.attributes.position) continue;
        var pos=mesh.geometry.attributes.position.array;
        var idx=mesh.geometry.index ? mesh.geometry.index.array : null;
        var base=verts.length/3;
        for (var k=0;k<pos.length;k+=3){
          verts.push(pos[k]*R, pos[k+1]*R, pos[k+2]*R);
        }
        if (idx){ for (var j=0;j<idx.length;j++) tris.push(base+idx[j]); }
        else { for (var j2=0;j2<verts.length/3-base;j2++) tris.push(base+j2); }
      }
      if (verts.length) out.push({name:o.name, verts:verts, tris:tris});
    });
    return out;
  }

  function saveBlob(blob, fname){
    var a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=fname;
    document.body.appendChild(a); a.click();
    setTimeout(function(){ URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  }
  function stamp(){ var d=new Date(); function p(n){return n<10?'0'+n:''+n;}
    return ''+d.getFullYear()+p(d.getMonth()+1)+p(d.getDate())+'_'+p(d.getHours())+p(d.getMinutes())+p(d.getSeconds()); }

  /* ---- OBJ：v + f，逐盘一个 o 对象 ---- */
  function buildOBJ(parts){
    var L=['# EGD 双波纹盘导出 · 单位 mm · D='+dmm().toFixed(0)+' · '+stamp()];
    parts.forEach(function(p){
      L.push('o ' + p.name);
      for (var i=0;i<p.verts.length;i+=3)
        L.push('v '+p.verts[i].toFixed(5)+' '+p.verts[i+1].toFixed(5)+' '+p.verts[i+2].toFixed(5));
      for (var j=0;j<p.tris.length;j+=3)
        L.push('f '+(p.tris[j]+1)+' '+(p.tris[j+1]+1)+' '+(p.tris[j+2]+1));
    });
    return new Blob([L.join('\n')+'\n'], {type:'text/plain;charset=utf-8'});
  }

  /* ---- STL：二进制，面法线由叉积算 ---- */
  function buildSTL(parts){
    var nf=0; parts.forEach(function(p){ nf += p.tris.length/3; });
    var buf=new ArrayBuffer(84+nf*50), dv=new DataView(buf);
    var hdr='EGD 双波纹盘 D='+dmm().toFixed(0)+' '+stamp();
    for (var h=0;h<84;h++) dv.setUint8(h, h<hdr.length?hdr.charCodeAt(h)&0xff:0);
    dv.setUint32(80, nf, true);
    var off=84;
    parts.forEach(function(p){
      for (var t=0;t<p.tris.length;t+=3){
        var a=p.tris[t]*3, b=p.tris[t+1]*3, c=p.tris[t+2]*3;
        var ux=p.verts[b]-p.verts[a], uy=p.verts[b+1]-p.verts[a+1], uz=p.verts[b+2]-p.verts[a+2];
        var vx=p.verts[c]-p.verts[a], vy=p.verts[c+1]-p.verts[a+1], vz=p.verts[c+2]-p.verts[a+2];
        var nx=uy*vz-uz*vy, ny=uz*vx-ux*vz, nz=ux*vy-uy*vx;
        var nl=Math.sqrt(nx*nx+ny*ny+nz*nz)||1; nx/=nl; ny/=nl; nz/=nl;
        dv.setFloat32(off,nx,true); dv.setFloat32(off+4,ny,true); dv.setFloat32(off+8,nz,true);
        var q=[a,b,c];
        for (var k=0;k<3;k++){ var ii=q[k];
          dv.setFloat32(off+12+k*12, p.verts[ii],true);
          dv.setFloat32(off+16+k*12, p.verts[ii+1],true);
          dv.setFloat32(off+20+k*12, p.verts[ii+2],true); }
        dv.setUint16(off+48,0,true); off+=50;
      }
    });
    return new Blob([buf], {type:'model/stl'});
  }

  /* ---- DXF R12：多视图工程图（主视 XY / 俯视 XZ / 侧视 YZ 三视图）+ 中心线 + 标注 ---- */
  function buildDXF(parts){
    var L=[], R=dmm()/2;
    function pair(c,v){ L.push(String(c)); L.push(String(v)); }
    pair(0,'SECTION'); pair(2,'HEADER'); pair(9,'$ACADVER'); pair(1,'AC1009'); pair(0,'ENDSEC');
    pair(0,'SECTION'); pair(2,'ENTITIES');
    function line(layer,x1,y1,x2,y2){ pair(0,'LINE'); pair(8,layer);
      pair(10,x1.toFixed(4)); pair(20,y1.toFixed(4)); pair(30,0);
      pair(11,x2.toFixed(4)); pair(21,y2.toFixed(4)); pair(31,0); }
    function poly(layer,pts){ if (pts.length<2) return;
      pair(0,'POLYLINE'); pair(8,layer); pair(66,1); pair(70,0);
      for (var i=0;i<pts.length;i++){ pair(0,'VERTEX'); pair(8,layer);
        pair(10,pts[i][0].toFixed(4)); pair(20,pts[i][1].toFixed(4)); pair(30,0); }
      pair(0,'SEQEND'); pair(8,layer); }
    function text(layer,x,y,h,s){ pair(0,'TEXT'); pair(8,layer);
      pair(10,x.toFixed(4)); pair(20,y.toFixed(4)); pair(30,0); pair(40,h); pair(1,s); }
    /* 视图布局：主视在原点上方，俯视在下方，侧视在右侧 */
    var views=[
      {n:'主视图 XY',layer:'FRONT', map:function(x,y,z){return [x,y];}, dx:0, dy:R*1.4},
      {n:'俯视图 XZ',layer:'TOP',   map:function(x,y,z){return [x,z];}, dx:0, dy:-R*1.4},
      {n:'侧视图 ZY',layer:'SIDE',  map:function(x,y,z){return [z,y];}, dx:R*2.4, dy:R*1.4}
    ];
    /* 每视图：按水平坐标分桶取竖直上下包络 → 上下两条轮廓折线 */
    views.forEach(function(v){
      var NB=72, lo=new Array(NB).fill(1e9), hi=new Array(NB).fill(-1e9), seen=new Array(NB).fill(0);
      parts.forEach(function(p){
        for (var i=0;i<p.verts.length;i+=3){
          var q=v.map(p.verts[i],p.verts[i+1],p.verts[i+2]);
          var u=q[0]+v.dx, ww=q[1]+v.dy;
          var bi=Math.floor((u+R)/(2*R)*(NB-1)); if (bi<0||bi>=NB) continue;
          if (ww<lo[bi]) lo[bi]=ww; if (ww>hi[bi]) hi[bi]=ww; seen[bi]=1;
        }
      });
      var top=[], bot=[];
      for (var b=0;b<NB;b++){ if (!seen[b]) continue;
        var uu=-R+2*R*b/(NB-1)+v.dx; top.push([uu,hi[b]]); bot.push([uu,lo[b]]); }
      poly(v.layer,top); poly(v.layer,bot);
      /* 中心线 + 外径参考 */
      line('CENTER', v.dx-R*1.05, v.dy, v.dx+R*1.05, v.dy);
      text('NOTE', v.dx-R, v.dy+R+R*0.18, R*0.09, v.n+'  1:1');
    });
    /* 尺寸标注：外径 */
    line('DIM', -R, -R*2.4, R, -R*2.4);
    line('DIM', -R, -R*2.5, -R, -R*2.3);
    line('DIM', R, -R*2.5, R, -R*2.3);
    text('NOTE', -R*0.2, -R*2.6, R*0.09, 'D='+dmm().toFixed(0)+' mm');
    pair(0,'ENDSEC'); pair(0,'EOF');
    return new Blob([L.join('\n')+'\n'], {type:'application/dxf'});
  }

  var go=document.getElementById('expGo');
  if (go) go.addEventListener('click', function(){
    try {
      updD();
      var parts=collect();
      if (!parts.length){ setStat('无曲面可导出（请先生成 3D）'); return; }
      var blob, ext;
      if (fmt==='obj'){ blob=buildOBJ(parts); ext='obj'; }
      else if (fmt==='stl'){ blob=buildSTL(parts); ext='stl'; }
      else { blob=buildDXF(parts); ext='dxf'; }
      var nv=0,nf=0; parts.forEach(function(p){ nv+=p.verts.length/3; nf+=p.tris.length/3; });
      var fname='EGD双波纹盘_'+scope+'_'+fmt.toUpperCase()+'_'+stamp()+'.'+ext;
      saveBlob(blob, fname);
      setStat('已导出 '+fname+' · '+nv+' 顶点 / '+nf+' 面 · '+(blob.size/1024).toFixed(0)+' KB');
    } catch (e){ setStat('导出失败：'+(e && e.message ? e.message : e)); }
  });
  /* 暴露给自动化验收：不下载，返回统计 */
  window.__EGD_EXPORT__ = function(){
    var parts=collect(), nv=0,nf=0;
    parts.forEach(function(p){ nv+=p.verts.length/3; nf+=p.tris.length/3; });
    return {fmt:fmt, scope:scope, parts:parts.length, verts:nv, faces:nf,
      obj:buildOBJ(parts).size, stl:buildSTL(parts).size, dxf:buildDXF(parts).size};
  };
})();
'''

# ---------- 注入：三处 rep 放在写 OUT 之前 ----------
block = (
    "\n# ===== 补丁174：红线处一键导出 OBJ/STL/DXF 浮窗 =====\n"
    "_P174_CSS = " + repr(CSS) + "\n"
    "_P174_DOM_OLD = " + repr(DOM_OLD) + "\n"
    "_P174_DOM_NEW = " + repr(DOM_NEW) + "\n"
    "_P174_JS = " + repr(JS) + "\n"
    "rep('</style>', _P174_CSS + '</style>', 'p174-css')\n"
    "rep(_P174_DOM_OLD, _P174_DOM_NEW, 'p174-dom')\n"
    "rep('</body>', '<script>\\n' + _P174_JS + '</script>\\n</body>', 'p174-js')\n"
    "print('  + 补丁174：红线处新增一键导出 OBJ/STL/DXF(多视图工程图) 浮窗，范围上/下/双盘，纯本地Blob')\n"
)
pos = gen.find(MARK)
gen2 = gen[:pos] + block + gen[pos:]
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen2)
print('patched generator p174, +%d bytes' % (len(gen2)-len(gen)))
