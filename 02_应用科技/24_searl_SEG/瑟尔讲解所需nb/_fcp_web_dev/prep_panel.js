/* prep_panel.js —— 截图前摆状态（拍右侧参数浮窗用）
   用法：node shot.js out.png 9341 "#panel" _fcp_web_dev/prep_panel.js
   关键：右侧浮窗是 position:fixed + overflow:auto（内部滚动），而 CDP 截图的 clip 走
   **文档坐标**，fixed 容器的内部滚动状态在快照里不可靠 ⇒ 直接裁会截到黑区/错位。
   破解：临时把面板改成静态布局，让它完整进入文档流，坐标就精确了。
   （同类坑已记在 harmonograph 项目的工作日志里） */
(function () {
  applyPreset(0);                        // 原版默认值
  stopRot();
  document.querySelectorAll('.card').forEach(c => c.classList.remove('fold'));  // 全部展开
  const p = document.getElementById('panel');
  if (p) {
    p.style.position = 'static';
    p.style.width = '344px';
    p.style.maxHeight = 'none';
    p.style.height = 'auto';
    p.style.overflow = 'visible';
    p.style.margin = '85px 0 0 12px';
  }
  return 'ok 面板转静态 | 滑条数=' + document.querySelectorAll('input[type=range]').length +
         ' | 卡片=' + document.querySelectorAll('.card').length;
})()
