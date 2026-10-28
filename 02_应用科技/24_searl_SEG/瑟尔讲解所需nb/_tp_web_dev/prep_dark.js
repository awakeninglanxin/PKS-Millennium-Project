(function () {
  var t = globalThis.__T;
  if (!t) return 'no __T';
  /* 深色背景 + 收起浮窗：验证背景切换与「不看参数只看图」的形态 */
  t.setPreset('surgeon');
  t.applyView('default');
  t.setExtra(['mesh', 'around']);
  t.setP('p', 30);
  t.setBg('#20222c');
  document.body.classList.add('off');
  var pb = document.getElementById('ptoggle'); if (pb) pb.textContent = '◂';
  t.onResize(); t.syncControls(); t.render();
  return 'dark bg=' + t.S.bg;
})()
