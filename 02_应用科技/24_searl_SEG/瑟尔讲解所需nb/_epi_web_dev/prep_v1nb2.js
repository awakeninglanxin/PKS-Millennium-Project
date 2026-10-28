(() => {
  const rs = window.__RS__, S = rs.S;
  /* ① 切 nb#2 原版外观：R=6, r=0.5, ρ=−1（= 单元1 的 −a r 号），θ 取完整闭合 */
  S.v1.skin = 'nb2'; S.v1.ratio = false; S.v1.R = 6; S.v1.r = 0.5; S.v1.k = -1;
  S.v1.thMode = 'close';
  const L = S.v1.layers;
  const set = { stator: 1, roller: 1, pen: 0, arm: 1, trace: 1, pt: 1, grid: 1 };
  for (const k in set) L[k] = set[k];
  S.showAxes = true;
  S.tau = 0.62;
  rs.applyTau();
  rs.render();
  return '① nb#1 → nb#2 外观 R=6 r=.5 ρ=-1 θ=' + S.v1.theta.toFixed(3) + ' pr=' + (6 + 0.5 * (1 + 1)).toFixed(3);
})()
