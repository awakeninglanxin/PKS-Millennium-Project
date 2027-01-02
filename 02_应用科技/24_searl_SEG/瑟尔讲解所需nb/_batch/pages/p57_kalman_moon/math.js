/* 绕月轨道 + 4 状态卡尔曼滤波（纯数组矩阵） */
(function () {
  var H = window.PG_H, DT = 0.01, BX = 1.0, BY = 1.151;
  function noise(k) { var f = Math.sin(12.9898 * k + 0.3) * 43758.5453; return 0.8 * (f - Math.floor(f)) - 0.4; }
  function advance(x, y, vx, vy, S) {
    var dx = -x, dy = -y, d2 = dx * dx + dy * dy, ar = S.gN / d2, ang = Math.atan2(dy, dx);
    var ax = ar * Math.cos(ang), ay = ar * Math.sin(ang);
    if (vx !== 0 || vy !== 0) { var tv = Math.atan2(vy, vx); ax -= S.constAccel * Math.cos(tv); ay -= S.constAccel * Math.sin(tv); }
    var nx = x + vx * DT + 0.5 * ax * DT * DT, ny = y + vy * DT + 0.5 * ay * DT * DT;
    var d1 = Math.sqrt((nx - 0) ** 2 + (ny - 0) ** 2);
    var ar1 = S.gN / d1, a1 = Math.atan2(-ny, -nx), ax1 = ar1 * Math.cos(a1), ay1 = ar1 * Math.sin(a1);
    var nvx = vx + 0.5 * (ax + ax1) * DT, nvy = vy + 0.5 * (ay + ay1) * DT;
    if (nx > BX) { nvx = -nvx; nx = BX; } if (nx < -BX) { nvx = -nvx; nx = -BX; }
    if (ny > BY) { nvy = -nvy; ny = BY; } if (ny < -BY) { nvy = -nvy; ny = -BY; }
    if (d1 < 0.1) { var th = Math.atan2(ny, nx); nx = 0.1 * Math.cos(th); ny = 0.1 * Math.sin(th); nvx = nvy = 0; }
    return [nx, ny, nvx, nvy, ax, ay];
  }
  function simulate(S, steps) {
    var x = -0.5, y = 0.2, vx = 0.6, vy = 0.2, traj = [], meas = [], filt = [], mse = [];
    var xk = [x, vx, y, vy], Pk = [0.1,0,0,0, 0,0.1,0,0, 0,0,0.1,0, 0,0,0,0];
    var Q0 = [2.5e-9, 5e-7, 5e-7, 1e-4], mc = Math.pow(10, S.measExp), axs = [], ays = [];
    var F = [1,0.01,0,0, 0,1,0,0, 0,0,1,0.01, 0,0,0,1];
    function mul(A, B, n, m, p) { var C = []; for (var i=0;i<n;i++) for (var j=0;j<p;j++) { var s=0; for (var k=0;k<m;k++) s += A[i*m+k]*B[k*p+j]; C[i*p+j]=s; } return C; }
    function T(A, n, m) { var C = []; for (var i=0;i<n;i++) for (var j=0;j<m;j++) C[j*n+i]=A[i*m+j]; return C; }
    function inv2(A) { var d=A[0]*A[3]-A[1]*A[2]; return [A[3]/d,-A[1]/d,-A[2]/d,A[0]/d]; }
    for (var i = 0; i < steps; i++) {
      var r = advance(x, y, vx, vy, S); x=r[0]; y=r[1]; vx=r[2]; vy=r[3]; axs.push(r[4]); ays.push(r[5]);
      if (traj.length < 350) traj.push([x, y]);
      if (i % (S.tInterval + 1) === 0) {
        var zx = x + mc * noise(meas.length * 2 + 1), zy = y + mc * noise(meas.length * 2 + 2);
        meas.push([zx, zy]);
        var win = axs.slice(-35), mn = win.length ? win.reduce(function(a,b){return a+b;},0)/win.length : 0;
        var qa = win.length > 1 ? win.reduce(function(a,b){return a+(b-mn)*(b-mn);},0)/win.length : 0;
        var Q = [qa*Q0[0],qa*Q0[1],0,0, qa*Q0[2],qa*Q0[3],0,0, 0,0,qa*Q0[0],qa*Q0[1], 0,0,qa*Q0[2],qa*Q0[3]];
        var Ft = T(F,4,4), xP = mul(F,xk,4,4,1), PP = mul(mul(F,Pk,4,4,4),Ft,4,4,4);
        for (var q = 0; q < 16; q++) PP[q] += Q[q];
        var yP = [zx - xP[0], zy - xP[2]];
        var Sk = [PP[0]+mc, PP[2], PP[2], PP[10]+mc];
        var Si = inv2(Sk), Hk = [1,0,0,0, 0,0,1,0], PHt = mul(PP,T(Hk,2,4),4,4,2);
        var K = mul(PHt, Si, 4, 2, 2);
        var xNew = [xP[0]+K[0]*yP[0]+K[1]*yP[1], xP[1]+K[2]*yP[0]+K[3]*yP[1], xP[2]+K[4]*yP[0]+K[5]*yP[1], xP[3]+K[6]*yP[0]+K[7]*yP[1]];
        var KH = mul(K,Hk,4,2,4), Iden=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1];
        Pk = []; for (var z=0;z<16;z++) Pk[z] = Iden[z] - KH[z];
        Pk = mul(Pk, PP, 4, 4, 4); xk = xNew;
        filt.push([xk[0], xk[2]]);
        mse.push((xk[0]-x)**2 + (xk[1]-vx)**2 + (xk[2]-y)**2 + (xk[3]-vy)**2);
        if (meas.length >= S.nPtsData) break;
      }
    }
    return { traj: traj, meas: meas, filt: filt, mse: mse };
  }
  function metrics(S) {
    var r = simulate(S, 900), last = r.filt[r.filt.length - 1] || [0,0];
    return { nMeas: r.meas.length, nTraj: r.traj.length, last: last.map(function (v) { return +v.toFixed(7); }),
             mseLast: +(r.mse[r.mse.length - 1] || 0).toFixed(9), mseSum: +r.mse.reduce(function(a,b){return a+b;},0).toFixed(7) };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, Hp);
    var r = simulate(S, 900);
    var M = H.draw2d(ctx, W, Hp, [], { range: [-1.2, -1.35, 1.2, 1.35], pad: 24, bg: false });
    ctx.strokeStyle = '#e2e8f0'; ctx.lineWidth = 1.2;
    for (var g = -1; g <= 1; g += 0.2) {
      ctx.beginPath(); ctx.moveTo(M.X(g), M.Y(1.35)); ctx.lineTo(M.X(g), M.Y(-1.35));
      ctx.moveTo(M.X(-1.2), M.Y(g)); ctx.lineTo(M.X(1.2), M.Y(g)); ctx.stroke();
    }
    ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(M.X(-1.2), M.Y(0)); ctx.lineTo(M.X(1.2), M.Y(0));
    ctx.moveTo(M.X(0), M.Y(1.35)); ctx.lineTo(M.X(0), M.Y(-1.35)); ctx.stroke();
    ctx.strokeRect(M.X(-1.2), M.Y(1.35), 2.4 * M.k, 2.7 * M.k);
    ctx.fillStyle = '#cbd5e1'; ctx.strokeStyle = '#64748b'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(M.X(0), M.Y(0), 0.1 * M.k, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
    var nT = S._gif ? Math.max(2, Math.round(2 + (r.traj.length - 2) * S.animT)) : r.traj.length;
    H.draw2d(ctx, W, Hp, [{ pts: r.traj.slice(0, nT), rgb: '#15803d', lw: 3.4 }], { range: [-1.2, -1.35, 1.2, 1.35], pad: 24, bg: false });
    var nf = S._gif ? Math.max(2, Math.round(2 + (r.filt.length - 2) * S.animT)) : r.filt.length;
    H.draw2d(ctx, W, Hp, [{ pts: r.filt.slice(0, nf), rgb: '#dc2626', lw: 2.8 }],
             { range: [-1.2, -1.35, 1.2, 1.35], pad: 24, bg: false });
    r.meas.slice(0, nf).forEach(function (p) {
      ctx.fillStyle = '#64748b';
      ctx.beginPath(); ctx.arc(M.X(p[0]), M.Y(p[1]), 2.6, 0, 2 * Math.PI); ctx.fill();
    });
    if (S._gif) {
      ctx.fillStyle = '#e2e8f0'; ctx.fillRect(24, Hp - 22, W - 48, 6);
      ctx.fillStyle = '#dc2626'; ctx.fillRect(24, Hp - 22, (W - 48) * S.animT, 6);
    }
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('gN=' + S.gN + '  constAccel=' + S.constAccel + '  meascov=10^' + S.measExp + '  N=' + r.meas.length, 14, 20);
  }
  window.PAGE_MATH = { advance: advance, simulate: simulate, metrics: metrics, draw2d: draw2d };
})();
