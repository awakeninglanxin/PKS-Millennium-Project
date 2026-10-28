/* prep_main.js —— 截图前摆状态（拍主画布用）
   用法：node shot.js out.png 9341 主图 _fcp_web_dev/prep_main.js
   注意：本脚本会被注入页面上下文、可能重复执行 ⇒ 必须包 IIFE，别用顶层 const。 */
(function () {
  applyPreset(1);                       // 预设② = 高密度 12 × 360（与原版参数上限一致）
  stopRot();
  return 'ok ka=' + S.ka + ' res=' + S.res + ' s=' + S.s + ' z=' + S.z + ' 段数=' + S.res * 2;
})()
