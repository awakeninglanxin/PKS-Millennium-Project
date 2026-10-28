/* 参数总览：8 组 (steps,bend) 各画一格，看形状是否随参数合理变化 */
const CASES = [
  [1, 5.35], [2, 5.35], [3, 5.35], [4, 5.35],
  [3, 2.0], [3, 10.0], [4, 4.0], [2, 7.7]
];
const cv = document.getElementById('main');
const COLS = 4, CELL = 320, LAB = 26;
const big = document.createElement('canvas');
big.width = COLS * CELL;
big.height = 2 * (CELL + LAB) + 44;
const g = big.getContext('2d');
g.fillStyle = '#0e0c14'; g.fillRect(0, 0, big.width, big.height);
g.fillStyle = '#cbb6ff'; g.font = 'bold 16px "Microsoft YaHei",sans-serif';
g.fillText('勾股树 · 8 组 (Steps, Bend) —— 页面真实渲染缩略（配色 Rainbow）', 12, 26);

for (let i = 0; i < CASES.length; i++) {
  setP('steps', CASES[i][0]);
  setP('bend', CASES[i][1]);
  setCmap('mmaRainbow');
  draw();
  const x = (i % COLS) * CELL, y = 44 + Math.floor(i / COLS) * (CELL + LAB);
  g.drawImage(cv, x + 8, y + 4, CELL - 16, CELL - 16);
  g.fillStyle = '#e8e4f5'; g.font = '14px Consolas,monospace';
  g.fillText('Steps=' + CASES[i][0] + '  Bend=' + CASES[i][1], x + 10, y + CELL + 14);
}
resetAll(); draw();
return big.toDataURL('image/png').split(',')[1];
