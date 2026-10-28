/* sheet_modes.js —— 三种上色方式 × 三种配色 的对比图（页面真实渲染） */
const CM = ['hsv', 'viridis', 'turbo'];
const MD = ['comp', 'dark', 'same'];
const cv = document.getElementById('main');
const CELL = 420, LAB = 26;
const big = document.createElement('canvas');
big.width = CM.length * CELL;
big.height = MD.length * (CELL + LAB) + 40;
const g = big.getContext('2d');
g.fillStyle = '#0e0c14'; g.fillRect(0, 0, big.width, big.height);
g.fillStyle = '#cbb6ff'; g.font = 'bold 15px "Microsoft YaHei",sans-serif';
g.fillText('上色方式对比（ka=8 res=180 s=2.5 z=0.6）· 列=hsv/viridis/turbo · 行=comp/dark/same', 10, 24);

setP('ka', 8); setP('res', 180); setP('s', 2.5); setP('z', 0.6);

for (let r = 0; r < MD.length; r++) {
  S.cmode = MD[r];
  for (let c = 0; c < CM.length; c++) {
    setCmap(CM[c]);
    draw();
    const x = c * CELL, y = 40 + r * (CELL + LAB);
    g.drawImage(cv, x + 6, y + 4, CELL - 12, CELL - 12);
    g.fillStyle = '#e8e4f5'; g.font = '13px Consolas,monospace';
    g.fillText(CM[c] + ' / ' + MD[r], x + 8, y + CELL + 14);
  }
}
S.cmode = 'comp'; setCmap('hsv');
return big.toDataURL('image/png').split(',')[1];
