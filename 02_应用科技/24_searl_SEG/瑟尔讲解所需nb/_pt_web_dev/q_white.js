const pts = [[510,520],[500,500],[515,545],[505,470]];
const out = pts.map(([x,y]) => {
  const e = document.elementFromPoint(x, y);
  if (!e) return x+','+y+' → null';
  const r = e.getBoundingClientRect();
  return x+','+y+' → <'+e.tagName.toLowerCase()+' id='+JSON.stringify(e.id)+' class='+JSON.stringify(e.className)+
    '> rect='+Math.round(r.x)+','+Math.round(r.y)+' '+Math.round(r.width)+'x'+Math.round(r.height)+
    ' bg='+getComputedStyle(e).backgroundColor;
});
/* 再报一下几个关键容器与 canvas 的几何 */
const info = {};
for (const id of ['main','stage','panel','ptoggle','wrap']) {
  const e = document.getElementById(id);
  if (!e) { info[id] = '（无此元素）'; continue; }
  const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
  info[id] = Math.round(r.x)+','+Math.round(r.y)+' '+Math.round(r.width)+'x'+Math.round(r.height)
    + ' pos='+cs.position+' display='+cs.display+' bg='+cs.backgroundColor+' z='+cs.zIndex;
}
const cv = document.getElementById('main');
info.canvasBitmap = cv ? cv.width+'x'+cv.height : '-';
return out.join(' || ') + '  ###  ' + JSON.stringify(info, null, 1);
