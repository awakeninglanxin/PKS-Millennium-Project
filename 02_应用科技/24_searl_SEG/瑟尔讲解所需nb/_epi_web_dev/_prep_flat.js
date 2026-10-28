(() => {
  const p = document.getElementById('panel');
  p.style.position = 'static'; p.style.maxHeight = 'none'; p.style.overflow = 'visible';
  p.style.height = 'auto'; p.style.width = 'auto'; p.style.minWidth = '0';
  const lay = p.parentElement; if (lay) { lay.style.display = 'block'; }
  window.scrollTo(0, 0);
  const ids = ['sUn','sur','surho','sN','sR3','sTh4','ckLock2'];
  return JSON.stringify(ids.map(i => {
    const e = document.getElementById(i);
    return e ? i + '=' + (e.value !== '' ? e.value : (e.checked ? 'on' : 'off')) : i + '=MISSING';
  }));
})()
