const out = [];
const all = document.querySelectorAll('*');
all.forEach(e => {
  const cs = getComputedStyle(e);
  if (cs.position === 'fixed' || cs.position === 'sticky' || cs.position === 'absolute') {
    const r = e.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return;
    out.push('<' + e.tagName.toLowerCase() + ' id=' + e.id + ' class="' + e.className + '"> '
      + cs.position + ' ' + Math.round(r.x) + ',' + Math.round(r.y) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)
      + ' bg=' + cs.backgroundColor + ' text="' + (e.textContent || '').trim().slice(0, 24) + '"');
  }
});
const cv = document.getElementById('main');
out.push('viewport=' + window.innerWidth + 'x' + window.innerHeight
  + ' canvasCss=' + JSON.stringify(cv.getBoundingClientRect().toJSON ? {x:Math.round(cv.getBoundingClientRect().x),y:Math.round(cv.getBoundingClientRect().y),w:Math.round(cv.getBoundingClientRect().width)} : {})
  + ' canvasBitmap=' + cv.width + 'x' + cv.height);
return out.join('\n');
