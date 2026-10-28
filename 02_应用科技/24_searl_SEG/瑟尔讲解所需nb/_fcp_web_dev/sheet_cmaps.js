/* sheet_cmaps.js —— 在页面里把「全部 18 种配色 + 原版黑白」画成一张总览大图
   （供 grab.js 执行）。每个格子都是页面真实渲染的 canvas 缩略。 */
const NAMES = CMAP_ORDER.slice();          // 18 种
const MODES = ['comp', 'dark', 'same'];

const cv = document.getElementById('main');
const COLS = 4, CELL = 300, LAB = 24;
const nRow = Math.ceil(NAMES.length / COLS);
const big = document.createElement('canvas');
big.width = COLS * CELL;
big.height = nRow * (CELL + LAB) + 40;
const g = big.getContext('2d');
g.fillStyle = '#0e0c14'; g.fillRect(0, 0, big.width, big.height);
g.fillStyle = '#cbb6ff'; g.font = 'bold 15px "Microsoft YaHei",sans-serif';
g.fillText('频率弦投影 · 18 种 colormap × 上色方式 comp（ka=8 res=120 s=2.5 z=0.6，正方画布）', 10, 24);

setP('ka', 8); setP('res', 120); setP('s', 2.5); setP('z', 0.6);
S.cmode = 'comp';

for (let i = 0; i < NAMES.length; i++) {
  setCmap(NAMES[i]);
  draw();
  const x = (i % COLS) * CELL, y = 40 + Math.floor(i / COLS) * (CELL + LAB);
  g.drawImage(cv, x + 6, y + 4, CELL - 12, CELL - 12);
  g.fillStyle = '#e8e4f5'; g.font = '13px Consolas,monospace';
  g.fillText(NAMES[i], x + 8, y + CELL + 12);
}

/* 最后补一格：原版黑白 */
setCmap('');
draw();
{
  const i = NAMES.length;
  const x = (i % COLS) * CELL, y = 40 + Math.floor(i / COLS) * (CELL + LAB);
  g.drawImage(cv, x + 6, y + 4, CELL - 12, CELL - 12);
  g.fillStyle = '#e8e4f5'; g.font = '13px Consolas,monospace';
  g.fillText('原版黑白（不用 cmap）', x + 8, y + CELL + 12);
}

setCmap('hsv');
return big.toDataURL('image/png').split(',')[1];
