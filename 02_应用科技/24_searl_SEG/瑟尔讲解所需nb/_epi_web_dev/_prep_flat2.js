(() => {
  const p = document.getElementById('panel');
  p.style.position='static'; p.style.maxHeight='none'; p.style.overflow='visible';
  p.style.height='auto'; p.style.width='auto'; p.style.minWidth='0';
  if (p.parentElement) p.parentElement.style.display='block';
  window.scrollTo(0,0);
  const out = {};
  ['cardG','cardRead','cardV1','cardV2','cardV3','cardV4'].forEach(id => {
    const e = document.getElementById(id);
    if (e) { const r = e.getBoundingClientRect(); out[id] = [Math.round(r.y + window.scrollY), Math.round(r.height)]; }
  });
  return JSON.stringify(out);
})()
