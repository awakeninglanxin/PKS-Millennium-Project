/* 配色总览：19 种配色各画一格（同参数 steps=3 bend=5.35） */
const NAMES = CMAP_ORDER.slice();
const cv = document.getElementById('main');
const COLS = 5, CELL = 260, LAB = 24;
const nRow = Math.ceil(NAMES.length / COLS);
const big = document.createElement('canvas');
big.width = COLS * CELL;
big.height = nRow * (CELL + LAB) + 44;
const g = big.getContext('2d');
g.fillStyle = '#0e0c14'; g.fillRect(0, 0, big.width, big.height);
g.fillStyle = '#cbb6ff'; g.font = 'bold 16px "Microsoft YaHei",sans-serif';
g.fillText('勾股树 · ' + NAMES.length + ' 种配色总览（Steps=3 Bend=5.35 Fill=0.7）', 12, 26);

setP('steps', 3); setP('bend', 5.35);
for (let i = 0; i < NAMES.length; i++) {
  setCmap(NAMES[i]);
  draw();
  const x = (i % COLS) * CELL, y = 44 + Math.floor(i / COLS) * (CELL + LAB);
  g.drawImage(cv, x + 6, y + 4, CELL - 12, CELL - 12);
  g.fillStyle = '#e8e4f5'; g.font = '13px Consolas,monospace';
  g.fillText(NAMES[i], x + 8, y + CELL + 12);
}
setCmap('mmaRainbow'); draw();
return big.toDataURL('image/png').split(',')[1];
