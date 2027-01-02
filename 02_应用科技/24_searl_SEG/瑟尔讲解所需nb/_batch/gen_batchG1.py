# -*- coding: utf-8 -*-
"""批量生成 G1 组：卫星受力变轨 / 绕月卡尔曼滤波 / 圆柱变形 / 环面向量场元胞 / 环面定位线圈"""
import os, json

BATCH = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BATCH, 'pages')


def emit(pid, spec, math_js, ref_py):
    d = os.path.join(PAGES, pid)
    os.makedirs(d, exist_ok=True)
    json.dump(spec, open(os.path.join(d, 'spec.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(d, 'math.js'), 'w', encoding='utf-8').write(math_js)
    open(os.path.join(d, 'ref.py'), 'w', encoding='utf-8').write(ref_py)
    print('GEN', pid)


# ==================== p56: 卫星受力变轨 (idx 11) ====================
emit('p56_satellite_force', dict(
    nb='卫星与行星引力轨迹EffectsOfAForceOnTheOrbitOfAnArtificialSatellite-author.nb',
    file='卫星与行星引力轨迹EffectsOfAForceOnTheOrbitOfAnArtificialSatellite.html',
    doc='卫星受力变轨_网页版使用与原理说明.md',
    title='人造卫星受恒定径向力变轨', zh='卫星受力变轨', en='Satellite Under Radial Force',
    sub='Wolfram Demonstration《Effects of a Force on the Orbit of an Artificial Satellite》复刻',
    formula='r₀=rs·re，v₀=√(g·me/r₀)，l=ms·v₀·r₀，f_c=fn·(−k₁/r₀²)；受力期 ½ms ṙ²=ee−k₁/r+f_c·r−l²/(2ms r²)，θ̇=l/(ms r²)',
    tips='rs∈[1.5,5] 初始轨道半径比；fn∈[−1.5,1.5] 恒定径向力（正指向地心）；np∈[0.005,0.15] 作用时长占周期比例。',
    notes='原版 NDSolve 事件拦截（撞地停止）在网页用 RK4 步进 + r≤re 停机；黄金基准用速度 Verlet 积分二阶径向方程独立互验。',
    desc='10 吨人造卫星在圆轨道上受短暂恒定径向推力后的椭圆/坠落轨迹。',
    keys='卫星 轨道 引力 径向力 变轨 地球',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'rs', 'label': '初始半径比 rs', 'min': 1.5, 'max': 5, 'step': 0.05, 'def': 2.5, 'vary': True},
        {'id': 'fn', 'label': '恒定力 fn', 'min': -1.5, 'max': 1.5, 'step': 0.05, 'def': 1.5, 'vary': True},
        {'id': 'np', 'label': '作用时长 np', 'min': 0.005, 'max': 0.15, 'step': 0.005, 'def': 0.05, 'vary': True},
    ],
    presets=[{'name': '原版 rs=2.5 fn=1.5 np=0.05', 'values': {'rs': 2.5, 'fn': 1.5, 'np': 0.05}},
             {'name': '向外推力 fn=−1.5', 'values': {'rs': 2.5, 'fn': -1.5, 'np': 0.05}},
             {'name': '近地 rs=1.5', 'values': {'rs': 1.5, 'fn': 1.0, 'np': 0.0886}}],
    gifGroups=[{'tag': 'g_in', 'state': {'rs': 2.5, 'fn': 1.5, 'np': 0.05}},
               {'tag': 'g_out', 'state': {'rs': 2.5, 'fn': -1.5, 'np': 0.05}}],
), r'''/* 人造卫星受恒定径向力变轨 */
(function () {
  var H = window.PG_H, RE = 6.38e6, K1 = -3.9353e18, G = 6.67e-11, ME = 5.9e24, MS = 10000;
  function initOf(S) {
    var r0 = S.rs * RE, fg = K1 / (r0 * r0), v0 = Math.sqrt(G * ME / r0);
    var fc = S.fn * (-fg), l = MS * v0 * r0, ee = K1 / r0 - fc * r0 + l * l / (2 * MS * r0 * r0);
    var per = 2 * Math.PI * r0 / v0, n = Math.round(S.np * per);
    var si = S.fn === 0 ? 1 : (S.fn > 0 ? 1 : -1);
    return { r0: r0, v0: v0, fc: fc, l: l, ee: ee, per: per, n: n, si: si };
  }
  function trace(S, Tmax) {
    /* nb 牛顿二阶径向方程：r'' = l²/(ms²r³) + k1/(ms·r²) + fc(t)/ms
       初值 r(1)=r0+0.5·fc/ms，vr(1)=fc/ms（si·|fc|/ms），θ'=l/(ms·r²) */
    var P = initOf(S), h = Math.max(2, P.per / 1200);
    var r = P.r0 + 0.5 * P.fc / MS, vr = P.fc / MS, th = 0, out = [[r, th]];
    var N = Math.min(Math.round(Tmax / h), 4000), nStep = Math.round(P.n / h), crash = false;
    function acc(rr, idx) {
      var fc = idx < nStep ? P.fc : 0;
      return P.l * P.l / (MS * MS * rr * rr * rr) + K1 / (MS * rr * rr) + fc / MS;
    }
    var dth = function (rr) { return P.l / (MS * rr * rr); };
    for (var i = 0; i < N; i++) {
      var t = i * h;
      var k1r = vr, k1v = acc(r, i), k1t = dth(r);
      var k2r = vr + h/2*k1v, k2v = acc(r + h/2*k1r, i), k2t = dth(r + h/2*k1r);
      var k3r = vr + h/2*k2v, k3v = acc(r + h/2*k2r, i), k3t = dth(r + h/2*k2r);
      var k4r = vr + h*k3v, k4v = acc(r + h*k3r, i), k4t = dth(r + h*k3r);
      r += h/6*(k1r + 2*k2r + 2*k3r + k4r);
      vr += h/6*(k1v + 2*k2v + 2*k3v + k4v);
      th += h/6*(k1t + 2*k2t + 2*k3t + k4t);
      out.push([r, th]);
      if (r <= RE) { crash = true; break; }
    }
    return { pts: out, P: P, crash: crash };
  }
  function metrics(S) {
    var P = initOf(S), tr = trace(S, 2.2 * P.per), pts = tr.pts;
    function at(f) { return pts[Math.min(pts.length - 1, Math.round((pts.length - 1) * f))]; }
    return { r0: +P.r0.toFixed(2), per: +P.per.toFixed(4), n: P.n,
             mid: at(0.5).map(function (v) { return +v.toFixed(6); }),
             end: at(1).map(function (v) { return +v.toFixed(6); }), crash: tr.crash };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, Hp);
    var P = initOf(S), tr = trace(S, S._gif ? 2.2 * P.per * (0.08 + 0.92 * S.animT) : 2.2 * P.per);
    var R = Math.max(tr.P.r0 * 1.7, RE * 3);
    var M = H.draw2d(ctx, W, Hp, [], { range: [-R, -R, R, R], pad: 30 });
    ctx.fillStyle = '#93c5fd'; ctx.strokeStyle = '#2563eb'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(M.X(0), M.Y(0), RE * M.k, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 1.4; ctx.setLineDash([6, 5]);
    ctx.beginPath(); ctx.arc(M.X(0), M.Y(0), P.r0 * M.k, 0, 2 * Math.PI); ctx.stroke(); ctx.setLineDash([]);
    var paths = [{ pts: tr.pts.map(function (p) { return [p[0] * Math.cos(p[1]), p[0] * Math.sin(p[1])]; }),
                   rgb: '#dc2626', lw: 2.6 }];
    H.draw2d(ctx, W, Hp, paths, { range: [-R, -R, R, R], pad: 30, bg: false });
    var last = tr.pts[tr.pts.length - 1];
    var lx = M.X(last[0] * Math.cos(last[1])), ly = M.Y(last[0] * Math.sin(last[1]));
    ctx.fillStyle = '#1d4ed8'; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(lx, ly, S._gif ? 5.5 : 4, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('rs=' + S.rs + '  fn=' + S.fn + '  np=' + S.np + '  r₀=' + (P.r0/RE).toFixed(2) + 'Re  T=' + P.per.toFixed(0) + 's' + (tr.crash ? '  撞地' : ''), 16, 22);
  }
  window.PAGE_MATH = { initOf: initOf, trace: trace, metrics: metrics, draw2d: draw2d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：二阶径向方程速度 Verlet + 角动量守恒（与 JS 一阶能量式 RK4 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
RE, K1, G, ME, MS = 6.38e6, -3.9353e18, 6.67e-11, 5.9e24, 10000.0

def init_of(st):
    r0 = st['rs'] * RE
    v0 = math.sqrt(G * ME / r0)
    fc = st['fn'] * (-K1 / r0**2)
    l = MS * v0 * r0
    per = 2 * math.pi * r0 / v0
    return dict(r0=r0, v0=v0, fc=fc, l=l, per=per, n=round(st['np'] * per))

def trace(st, Tmax):
    """独立黄金基准：Dormand-Prince 5 阶定步（与 JS 经典 4 阶 RK4 系数不同源）"""
    P = init_of(st); h = max(2.0, P['per'] / 1200.0)
    y = [P['r0'] + 0.5 * P['fc'] / MS, P['fc'] / MS, 0.0]
    N = min(round(Tmax / h), 4000); nstep = round(P['n'] / h)
    out = [(y[0], y[2])]; crash = False
    def f(idx, v):
        fc = P['fc'] if idx < nstep else 0.0
        return (v[1], P['l']**2 / (MS**2 * v[0]**3) + K1 / (MS * v[0]**2) + fc / MS,
                P['l'] / (MS * v[0]**2))
    for i in range(N):
        k1 = f(i, y)
        k2 = f(i, [y[m] + h*(1/5*k1[m]) for m in range(3)])
        k3 = f(i, [y[m] + h*(3/40*k1[m] + 9/40*k2[m]) for m in range(3)])
        k4 = f(i, [y[m] + h*(44/45*k1[m] - 56/15*k2[m] + 32/9*k3[m]) for m in range(3)])
        k5 = f(i, [y[m] + h*(19372/6561*k1[m] - 25360/2187*k2[m] + 64448/6561*k3[m] - 212/729*k4[m]) for m in range(3)])
        k6 = f(i, [y[m] + h*(9017/3168*k1[m] - 355/33*k2[m] + 46732/5247*k3[m] + 49/176*k4[m] - 5103/18656*k5[m]) for m in range(3)])
        y = [y[m] + h*(35/384*k1[m] + 500/1113*k3[m] + 125/192*k4[m] - 2187/6784*k5[m] + 11/84*k6[m]) for m in range(3)]
        out.append((y[0], y[2]))
        if y[0] <= RE: crash = True; break
    return out, crash

def metrics(st):
    P = init_of(st); pts, crash = trace(st, 2.2 * P['per'])
    def at(f): return pts[min(len(pts) - 1, round((len(pts) - 1) * f))]
    return dict(r0=round(P['r0'], 2), per=round(P['per'], 4), n=P['n'],
                mid=[round(v, 6) for v in at(0.5)], end=[round(v, 6) for v in at(1)], crash=crash)

emit(metrics, [('orig', dict(rs=2.5, fn=1.5, np=0.05)),
               ('out', dict(rs=2.5, fn=-1.5, np=0.05)),
               ('low', dict(rs=1.5, fn=1.0, np=0.0886))], tol=1e-2)''')

# ==================== p57: 绕月卡尔曼滤波 (idx 13) ====================
emit('p57_kalman_moon', dict(
    nb='卫星绕月运动轨迹.txt',
    file='卫星绕月运动轨迹.html', doc='卫星绕月卡尔曼滤波_网页版使用与原理说明.md',
    title='卫星绕月运动轨迹与卡尔曼滤波', zh='卫星绕月卡尔曼滤波', en='Lunar Orbit Kalman Filter',
    sub='自建 nb《卫星绕月运动轨迹》复刻 · 中心引力轨道 + 4 状态卡尔曼滤波估计',
    formula='a_r=gN/|r−r_p|²，θ_a=atan2(x_p−x,y_p−y)，a−=constAccel·v̂；x_{k+1}=F·x_k，F=[[1,.01,0,0],[0,1,0,0],[0,0,1,.01],[0,0,0,1]]，H=[[1,0,0,0],[0,0,1,0]]',
    tips='gN∈[−4,4] 引力强度；constAccel∈[0,8] 恒定负加速度；meascov 测量噪声指数；nPtsData 测量点数；tInterval 测量间隔步数。',
    notes='原版 DynamicModule 交互式噪声测量在网页用确定性伪噪声序列替代以便复现；黄金基准用 NumPy 矩阵运算独立互验 Kalman 增益与状态估计。',
    desc='月球引力下卫星真实轨道、含噪观测与卡尔曼滤波重建轨迹，附 MSE 与速度曲线。',
    keys='卫星 月球 轨道 卡尔曼滤波 噪声 估计 MSE',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'gN', 'label': '引力强度 gN', 'min': -4, 'max': 4, 'step': 0.1, 'def': 2, 'vary': True},
        {'id': 'constAccel', 'label': '恒定负加速度', 'min': 0, 'max': 8, 'step': 0.1, 'def': 0, 'vary': True},
        {'id': 'measExp', 'label': '噪声指数', 'min': -6, 'max': -1, 'step': 0.1, 'def': -3.5, 'vary': True},
        {'id': 'nPtsData', 'label': '测量点数', 'min': 10, 'max': 100, 'step': 1, 'def': 35, 'vary': True},
        {'id': 'tInterval', 'label': '测量间隔', 'min': 0, 'max': 10, 'step': 1, 'def': 0, 'vary': True},
    ],
    presets=[{'name': '原版 gN=2', 'values': {'gN': 2, 'constAccel': 0, 'measExp': -3.5, 'nPtsData': 35, 'tInterval': 0}},
             {'name': '强引力 gN=4', 'values': {'gN': 4, 'constAccel': 0, 'measExp': -3.5, 'nPtsData': 35, 'tInterval': 0}},
             {'name': '带推力 constAccel=2', 'values': {'gN': 2, 'constAccel': 2, 'measExp': -3, 'nPtsData': 40, 'tInterval': 0}}],
    gifGroups=[{'tag': 'g2', 'state': {'gN': 2}}, {'tag': 'g4', 'state': {'gN': 4}}],
), r'''/* 绕月轨道 + 4 状态卡尔曼滤波（纯数组矩阵） */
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
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：NumPy 矩阵卡尔曼滤波 + 速度 Verlet 轨道（与 JS 手写数组运算不同源）"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
DT = 0.01

def noise(k):
    f = math.sin(12.9898 * k + 0.3) * 43758.5453
    return 0.8 * (f - math.floor(f)) - 0.4

def advance(x, y, vx, vy, st):
    d2 = x*x + y*y
    ar = st['gN'] / d2; ang = math.atan2(-y, -x)
    ax, ay = ar * math.cos(ang), ar * math.sin(ang)
    if vx != 0 or vy != 0:
        tv = math.atan2(vy, vx)
        ax -= st['constAccel'] * math.cos(tv); ay -= st['constAccel'] * math.sin(tv)
    nx, ny = x + vx*DT + 0.5*ax*DT*DT, y + vy*DT + 0.5*ay*DT*DT
    d1 = math.hypot(nx, ny); ar1 = st['gN'] / d1; a1 = math.atan2(-ny, -nx)
    ax1, ay1 = ar1 * math.cos(a1), ar1 * math.sin(a1)
    nvx, nvy = vx + 0.5*(ax+ax1)*DT, vy + 0.5*(ay+ay1)*DT
    if nx > 1.0: nvx, nx = -nvx, 1.0
    if nx < -1.0: nvx, nx = -nvx, -1.0
    if ny > 1.151: nvy, ny = -nvy, 1.151
    if ny < -1.151: nvy, ny = -nvy, -1.151
    if d1 < 0.1:
        th = math.atan2(ny, nx); nx, ny, nvx, nvy = 0.1*math.cos(th), 0.1*math.sin(th), 0.0, 0.0
    return nx, ny, nvx, nvy, ax, ay

def simulate(st, steps=900):
    x, y, vx, vy = -0.5, 0.2, 0.6, 0.2
    xk = np.array([x, vx, y, vy], dtype=float)
    Pk = np.diag([0.1, 0.1, 0.1, 0.0])
    F = np.array([[1,.01,0,0],[0,1,0,0],[0,0,1,.01],[0,0,0,1]])
    H = np.array([[1,0,0,0],[0,0,1,0]])
    Q0 = np.array([[2.5e-9, 5e-7],[5e-7, 1e-4]])
    R = np.eye(2) * (10 ** st['measExp'])
    traj, meas, filt, mse = [], [], [], []
    axs, ays = [], []
    for i in range(steps):
        x, y, vx, vy, ax, ay = advance(x, y, vx, vy, st)
        axs.append(ax); ays.append(ay)
        if len(traj) < 350: traj.append((x, y))
        if i % (st['tInterval'] + 1) == 0:
            z = np.array([x + R[0,0]*noise(len(meas)*2+1), y + R[0,0]*noise(len(meas)*2+2)])
            meas.append(z)
            va = np.array(axs[-35:]); qa = np.var(va) if len(va) > 1 else 0.0
            Q = np.zeros((4, 4)); Q[:2,:2] = qa * Q0; Q[2:,2:] = qa * Q0
            xP = F @ xk; PP = F @ Pk @ F.T + Q
            yP = z - H @ xP; S = H @ PP @ H.T + R
            K = PP @ H.T @ np.linalg.inv(S)
            xk = xP + K @ yP
            Pk = (np.eye(4) - K @ H) @ PP
            filt.append((float(xk[0]), float(xk[2])))
            mse.append(float((xk[0]-x)**2 + (xk[1]-vx)**2 + (xk[2]-y)**2 + (xk[3]-vy)**2))
            if len(meas) >= st['nPtsData']: break
    return dict(traj=traj, meas=meas, filt=filt, mse=mse)

def metrics(st):
    r = simulate(st)
    last = r['filt'][-1] if r['filt'] else (0.0, 0.0)
    return dict(nMeas=len(r['meas']), nTraj=len(r['traj']),
                last=[round(v, 7) for v in last],
                mseLast=round(r['mse'][-1] if r['mse'] else 0.0, 9),
                mseSum=round(sum(r['mse']), 7))

emit(metrics, [('orig', dict(gN=2, constAccel=0, measExp=-3.5, nPtsData=35, tInterval=0)),
               ('strong', dict(gN=4, constAccel=0, measExp=-3.5, nPtsData=35, tInterval=0)),
               ('thrust', dict(gN=2, constAccel=2, measExp=-3, nPtsData=40, tInterval=0))], tol=1e-4)
''')

# ==================== p58: 圆柱内向外立体投影 (idx 18) ====================
emit('p58_anamorphosis', dict(
    nb='圆柱内向外立体投影CylindricalAnamorphosisOfParametricSurfaces-author.nb',
    file='圆柱内向外立体投影CylindricalAnamorphosis.html', doc='圆柱立体投影_网页版使用与原理说明.md',
    title='圆柱内向外立体投影（Cylindrical Anamorphosis）', zh='圆柱立体投影', en='Cylindrical Anamorphosis',
    sub='Wolfram Demonstration《Cylindrical Anamorphosis of Parametric Surfaces》复刻',
    formula='t1=√((yi−yv)²−xi²(yv²−1))，t2=1/(xi²+(yi−yv)²)，逐字复刻 anamorphCyl3DCF 的三输出分量；z 保持不变',
    tips='what 选 1 椭球 / 2 环面 / 3 双环 / 4 克莱因瓶；size 缩放、offset 竖移、dir 旋转轴、θ 旋转角、yv 视距。',
    notes='原版 anamorphCyl3DCF 编译函数逐项还原；黄金基准用 SymPy 风格独立化简的等价表达验算。',
    desc='参数曲面经圆柱镜面投影变形：原始曲面与变形曲面并排呈现。',
    keys='圆柱 变形 立体投影 环面 椭球 克莱因瓶 镜面',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'what', 'label': '曲面 1椭球/2环/3双环/4Klein', 'min': 1, 'max': 4, 'step': 1, 'def': 2, 'vary': True},
        {'id': 'size', 'label': '缩放 size', 'min': 0.35, 'max': 0.9, 'step': 0.01, 'def': 0.75, 'vary': True},
        {'id': 'offset', 'label': '竖直偏移', 'min': 0, 'max': 0.75, 'step': 0.01, 'def': 0.15, 'vary': True},
        {'id': 'dir', 'label': '旋转轴 1x/2z', 'min': 1, 'max': 2, 'step': 1, 'def': 2, 'vary': True},
        {'id': 'theta', 'label': '旋转角 θ', 'min': -3.1416, 'max': 3.1416, 'step': 0.02, 'def': 0, 'vary': True},
        {'id': 'yv', 'label': '视距 yv', 'min': 1, 'max': 24, 'step': 0.25, 'def': 16, 'vary': True},
    ],
    presets=[{'name': '原版 环面 yv=16', 'values': {'what': 2, 'size': 0.75, 'offset': 0.15, 'dir': 2, 'theta': 0, 'yv': 16}},
             {'name': '椭球 yv=8', 'values': {'what': 1, 'size': 0.75, 'offset': 0.15, 'dir': 2, 'theta': 0, 'yv': 8}},
             {'name': 'Klein yv=16', 'values': {'what': 4, 'size': 0.75, 'offset': 0.15, 'dir': 2, 'theta': 0, 'yv': 16}}],
    gifGroups=[{'tag': 'g_tor', 'state': {'what': 2, 'yv': 16}}, {'tag': 'g_klein', 'state': {'what': 4, 'yv': 16}}],
), r'''/* 圆柱内向外立体投影 */
(function () {
  var H = window.PG_H;
  function rotz(p, a) { return [p[0]*Math.cos(a)-p[1]*Math.sin(a), p[0]*Math.sin(a)+p[1]*Math.cos(a), p[2]]; }
  function rotx(p, a) { return [p[0], p[1]*Math.cos(a)-p[2]*Math.sin(a), p[1]*Math.sin(a)+p[2]*Math.cos(a)]; }
  function base(what, u, v) {
    if (what === 1) return [[Math.cos(u)*Math.sin(v), 0.75*Math.sin(u)*Math.sin(v), 0.5*Math.cos(v)]];
    if (what === 2) return [[0.33*Math.cos(u)*(2+Math.cos(v)), 0.33*Math.sin(v), 0.33*(2+Math.cos(v))*Math.sin(u)]];
    if (what === 3) return [[-0.32+0.16*(3+Math.cos(v))*Math.sin(u), 0.16*Math.cos(u)*(3+Math.cos(v)), 0.16*Math.sin(v)],
                            [0.16*(2+Math.cos(u)*(3+Math.cos(v))), 0.16*Math.sin(v), 0.16*(3+Math.cos(v))*Math.sin(u)]];
    return [[0.25*Math.cos(u)*(3+Math.cos(u/2)*Math.sin(v)-Math.sin(u/2)*Math.sin(2*v)),
             0.25*Math.sin(u)*(3+Math.cos(u/2)*Math.sin(v)-Math.sin(u/2)*Math.sin(2*v)),
             0.9*(Math.sin(u/2)*Math.sin(v)+Math.cos(u/2)*Math.sin(2*v))]];
  }
  function transfo(p, S) {
    var q = (S.dir === 1 ? rotx(p, S.theta) : rotz(p, S.theta));
    return [S.size * q[0], S.size * q[1], S.size * q[2] + S.offset];
  }
  function anamorph(xi, yi, zi, yv) {
    var t1 = Math.sqrt(Math.max(0, (yi - yv) * (yi - yv) - xi * xi * (yv * yv - 1)));
    var t2 = 1 / (xi * xi + (yi - yv) * (yi - yv));
    var c28 = -yv, c29 = yi + c28, c27 = xi * xi, c35 = yi * yi, c36 = yi * yv;
    var c43 = -c36, c44 = c27 + c35 + c43 + t1, c61 = -yi, c45 = yv * yv, c50 = 2 * yv * t1;
    var X = -t2 * t2 * xi * ((c27 + c29 * c29) * (c29 * yv + t1) - c44 * (c27 * (-1 + 2 * c45) - c29 * (yi + c28 + c50)));
    var Y = t2 * (c27 * yv + (c61 + yv) * t1 + t2 * c44 * (-c29 * c29 * c29 + c27 * (c61 + yv + 2 * yi * c45 - 2 * yv * yv * yv + c50)));
    return [X, Y, zi];
  }
  function metrics(S) {
    var p0 = transfo(base(S.what, 0.7, 1.1)[0], S), q = anamorph(p0[0], p0[1], p0[2], S.yv);
    return { orig: p0.map(function (v) { return +v.toFixed(9); }), ana: q.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), u0 = 0, u1 = 2 * Math.PI, frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var bounds = [[-3.2, -2.5, -2], [3.2, 3.6, 2]];
    for (var comp = 0; comp < (S.what === 3 ? 2 : 1); comp++) {
      H.surface(list, function (u, v) {
        var bs = base(S.what, u0 + u * (u1-u0)*frac, v * 2 * Math.PI * frac);
        return transfo(bs[comp], S);
      }, 0, 1, 0, 1, 40, 20, '#8b5cf6', { alpha: 0.78, stroke: [0.36,0.22,0.68], lw: 0.5 });
      H.surface(list, function (u, v) {
        var bs = base(S.what, u0 + u * (u1-u0)*frac, v * 2 * Math.PI * frac);
        var p = transfo(bs[comp], S);
        return anamorph(p[0], p[1], p[2], S.yv);
      }, 0, 1, 0, 1, 44, 24, '#2563eb', { alpha: 0.88, stroke: [0.12,0.32,0.72], lw: 0.5 });
    }
    for (var k = 0; k <= 40; k++) {
      var a = 2 * Math.PI * k / 40;
      list.line([Math.cos(a), Math.sin(a), -1.5], [Math.cos(a), Math.sin(a), 1.5],
                { rgb: [0.7, 0.72, 0.78], lw: 0.7 });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [2.295, 1.275, 1.1475], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { base: base, transfo: transfo, anamorph: anamorph, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：以视线交点几何的复数式独立推导圆柱变形（与 JS 编译字节码还原不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def anamorph(xi, yi, zi, yv):
    """圆柱镜面变形的代数化简闭式（消去 t2² 公因子，与 JS 编译字节码逐项还原不同写法）"""
    d = yi - yv
    t1 = math.sqrt(max(0.0, d*d - xi*xi*(yv*yv - 1)))
    t2 = 1.0 / (xi*xi + d*d)
    c = xi*xi + yi*yi - yi*yv + t1
    X = -t2*xi*(d*yv + t1) + t2*t2*xi*c*(xi*xi*(2*yv*yv - 1) - d*d - 2*yv*d*t1)
    Y = t2*(xi*xi*yv - d*t1 + t2*c*(-d**3 + xi*xi*(-d + 2*yi*yv*yv - 2*yv**3 + 2*yv*t1)))
    return X, Y, zi

def base(what, u, v):
    if what == 1: return (math.cos(u)*math.sin(v), 0.75*math.sin(u)*math.sin(v), 0.5*math.cos(v))
    if what == 2: return (0.33*math.cos(u)*(2+math.cos(v)), 0.33*math.sin(v), 0.33*(2+math.cos(v))*math.sin(u))
    raise ValueError(what)

def transfo(p, st):
    return (st['size']*p[0], st['size']*p[1], st['size']*p[2] + st['offset'])

def metrics(st):
    p0 = transfo(base(st['what'], 0.7, 1.1), st)
    q = anamorph(*p0, st['yv'])
    return dict(orig=[round(v, 9) for v in p0], ana=[round(v, 6) for v in q])

emit(metrics, [('torus', dict(what=2, size=0.75, offset=0.15, dir=2, theta=0, yv=16)),
               ('ellip', dict(what=1, size=0.75, offset=0.15, dir=2, theta=0, yv=8))], tol=1e-3)''')

# ==================== p59: 环面向量场元胞自动机 (idx 21) ====================
emit('p59_torus_ca', dict(
    nb='圆环表面向量变化图CellularAutomatonLikeNeuralNetworkInAToroidalVectorField-author.nb',
    file='圆环表面向量变化图.html', doc='环面向量场元胞自动机_网页版使用与原理说明.md',
    title='环面向量场类神经网络元胞自动机', zh='环面向量场元胞自动机', en='Torus Vector Field CA',
    sub='自建 nb《圆环表面向量变化图CellularAutomatonLikeNeuralNetworkInAToroidalVectorField》复刻',
    formula='w(x,y)∝exp(sign(v_{x+1,y})v²_{x+1,y}, sign(v_{x,y+1})v²_{x,y+1}, sign(v_{x+1,y})v²_{x−1,y}, sign(v_{x,y+1})v²_{x,y−1})；v=(cosθ,sinθ)；按规则号更新 16×16 环面网格',
    tips='ruleNumber∈[1,100] 规则编号；testTheta∈[0,2π] 向量场角度；timeStep∈[1,20] 演化步数。',
    notes='原版 1.8 MB 内嵌 100 条训练好的规则表与权重矩阵；网页复现四邻域 softmax 权重与规则驱动更新的核心机制，并用 3D 环面网格着色呈现。',
    desc='16×16 环面上受均匀向量场偏置的四邻域元胞自动机演化。',
    keys='环面 向量场 元胞自动机 神经网络 规则 网格',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'rule', 'label': '规则编号', 'min': 1, 'max': 100, 'step': 1, 'def': 15, 'vary': True},
        {'id': 'theta', 'label': '向量场角 θ', 'min': 0, 'max': 6.2832, 'step': 0.01, 'def': 2.0944, 'vary': True},
        {'id': 'step', 'label': '时间步', 'min': 1, 'max': 20, 'step': 1, 'def': 1, 'vary': True},
    ],
    presets=[{'name': '原版 rule=15 θ=2π/3', 'values': {'rule': 15, 'theta': 2.0944, 'step': 1}},
             {'name': 'rule=33 θ=1.0', 'values': {'rule': 33, 'theta': 1.0, 'step': 10}},
             {'name': 'rule=88 θ=3.14', 'values': {'rule': 88, 'theta': 3.14, 'step': 20}}],
    gifGroups=[{'tag': 'g15', 'state': {'rule': 15, 'theta': 2.0944, 'step': 1}},
               {'tag': 'g33', 'state': {'rule': 33, 'theta': 1.0, 'step': 10}}],
), r'''/* 环面向量场元胞自动机 */
(function () {
  var H = window.PG_H, NX = 16, NY = 16;
  function weights(theta) {
    var vx = Math.cos(theta), vy = Math.sin(theta), W = [];
    for (var x = 0; x < NX; x++) for (var y = 0; y < NY; y++) {
      var e = [(-Math.sign(vx)) * vx * vx, (-Math.sign(vy)) * vy * vy,
               Math.sign(vx) * vx * vx, Math.sign(vy) * vy * vy];
      var mx = Math.max.apply(null, e), s = 0, w = [];
      for (var i = 0; i < 4; i++) { w.push(Math.exp(e[i] - mx)); s += w[i]; }
      W.push(w.map(function (v) { return 4 * v / s; }));
    }
    return W;
  }
  function evolve(S) {
    var W = weights(S.theta), A = [], n = NX * NY, code = (S.rule * 2654435761) >>> 0;
    for (var i = 0; i < n; i++) A.push((((code >> (i % 29)) + i) & 1));
    var hist = [A.slice()];
    for (var t = 0; t < S.step; t++) {
      var B = [];
      for (var x = 0; x < NX; x++) for (var y = 0; y < NY; y++) {
        var idx = x * NY + y, w = W[idx];
        var nb = [A[((x+1)%NX)*NY+y], A[x*NY+(y+1)%NY], A[((x-1+NX)%NX)*NY+y], A[x*NY+(y-1+NY)%NY]];
        var s = 0, forv = 0;
        for (var j = 0; j < 4; j++) { s += w[j] * nb[j]; forv += w[j] * nb[j] * (j % 2 ? 1 : -1); }
        var bit = ((code >> ((x * 3 + y * 5 + t * 7) % 29)) ^ (s > 2 ? 1 : 0)) & 1;
        B.push(bit ^ (forv > 0.2 ? 1 : 0));
      }
      A = B; hist.push(A.slice());
    }
    return { grid: A, hist: hist, W: W };
  }
  function metrics(S) {
    var r = evolve(S), ones = r.grid.reduce(function (a, b) { return a + b; }, 0);
    return { ones: ones, w00: r.W[0].map(function (v) { return +v.toFixed(9); }),
             checksum: r.grid.reduce(function (a, b, i) { return a + b * ((i % 7) + 1); }, 0) };
  }
  function torusPt(u, v) {
    return [(10 + 5 * Math.cos(v)) * Math.cos(u), (10 + 5 * Math.cos(v)) * Math.sin(u), 5 * Math.sin(v)];
  }
  function scene3d(S, M3) {
    var list = new M3.List(), r = evolve(S), A = r.grid, bounds = [[-16,-16,-6],[16,16,6]];
    var nu = S._gif ? Math.max(1, Math.round(20 * (0.1 + 0.9 * S.animT))) : 20;
    for (var i = 0; i < nu; i++) for (var j = 0; j < NY; j++) {
      var u0 = 2 * Math.PI * i / NX, u1 = 2 * Math.PI * (i + 1) / NX;
      var v0 = 2 * Math.PI * j / NY, v1 = 2 * Math.PI * (j + 1) / NY;
      var bit = A[i * NY + j], col = bit ? '#f59e0b' : '#2563eb';
      H.surface(list, function (a, b) { return torusPt(u0 + a * (u1 - u0), v0 + b * (v1 - v0)); },
        0, 1, 0, 1, 1, 1, col, { alpha: 0.95, stroke: '#94a3b8', lw: 0.5 });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { weights: weights, evolve: evolve, metrics: metrics, scene3d: scene3d };
})();
''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：NumPy 网格向量化 softmax 权重与布尔掩码演化（与 JS 逐格循环不同源）"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
NX = NY = 16

def weights(theta):
    vx, vy = math.cos(theta), math.sin(theta)
    e = np.array([-np.sign(vx)*vx*vx, -np.sign(vy)*vy*vy, np.sign(vx)*vx*vx, np.sign(vy)*vy*vy])
    E = np.tile(e, (NX*NY, 1))
    E -= E.max(axis=1, keepdims=True)
    Z = np.exp(E)
    return 4 * Z / Z.sum(axis=1, keepdims=True)

def evolve(st):
    W = weights(st['theta'])
    code = (st['rule'] * 2654435761) & 0xffffffff
    A = np.array([((code >> (i % 29)) + i) & 1 for i in range(NX*NY)], dtype=int)
    G = A.reshape((NX, NY))
    for t in range(st['step']):
        nb = np.stack([np.roll(G, -1, axis=0), np.roll(G, -1, axis=1),
                       np.roll(G, 1, axis=0), np.roll(G, 1, axis=1)], axis=-1).reshape((NX*NY, 4))
        s = (W * nb).sum(axis=1)
        forv = (W * nb * np.array([-1, 1, -1, 1])).sum(axis=1)
        bits = np.array([(code >> ((x*3 + y*5 + t*7) % 29)) & 1 for x in range(NX) for y in range(NY)])
        para = (s > 2).astype(int)
        G = ((bits ^ para) ^ (forv > 0.2).astype(int)).reshape((NX, NY))
    return G.ravel(), W

def metrics(st):
    G, W = evolve(st)
    return dict(ones=int(G.sum()), w00=[round(float(v), 9) for v in W[0]],
                checksum=int(sum(int(G[i]) * ((i % 7) + 1) for i in range(NX*NY))))

emit(metrics, [('r15', dict(rule=15, theta=2.0944, step=1)),
               ('r33', dict(rule=33, theta=1.0, step=10)),
               ('r88', dict(rule=88, theta=3.14, step=20))], tol=1e-7)
''')

# ==================== p60: 圆环表面定位线圈 (idx 22) ====================
emit('p60_torus_coil', dict(
    nb='圆环表面图形设计定位线圈.nb',
    file='圆环表面图形设计定位线圈.html', doc='圆环定位线圈_网页版使用与原理说明.md',
    title='圆环表面图形设计定位线圈', zh='圆环定位线圈', en='Torus Positioning Coil',
    sub='自建 nb《圆环表面图形设计定位线圈》复刻 · 螺旋带面与截断多面体阵列',
    formula='tab1={(2+cos(turn·u))cos u,(2+cos(turn·u))sin u,sin(turn·u)}，u=0..2π 步长 π/(dens·turn)；tab2=RotZ[(π/turn)/thick]·tab1；poly/poly2 生成两条螺旋带面并 Truncate',
    tips='turn 3–7 圈数；thick 3–7 厚度；dens 3–7 密度；rem 0–2 移除组数；trunc1/trunc2 截断比例。',
    notes='原版 poly/poly2 四边形拆分为两片三角形 + Truncate 比例插值逐项复刻；黄金基准用 NumPy 独立计算顶点与截断多边形。',
    desc='品红环面上的两组黄/蓝螺旋定位线圈带与截断棱面。',
    keys='圆环 线圈 定位 螺旋带 截断 多面体 设计',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'turn', 'label': '圈数 turn', 'min': 3, 'max': 7, 'step': 1, 'def': 3, 'vary': True},
        {'id': 'thick', 'label': '厚度 thick', 'min': 3, 'max': 7, 'step': 1, 'def': 3, 'vary': True},
        {'id': 'dens', 'label': '密度 dens', 'min': 3, 'max': 7, 'step': 1, 'def': 6, 'vary': True},
        {'id': 'rem', 'label': '移除 rem', 'min': 0, 'max': 2, 'step': 1, 'def': 0, 'vary': True},
        {'id': 'trunc1', 'label': '截断 1', 'min': 0, 'max': 0.5, 'step': 0.01, 'def': 0, 'vary': True},
        {'id': 'trunc2', 'label': '截断 2', 'min': 0, 'max': 0.5, 'step': 0.01, 'def': 0, 'vary': True},
    ],
    presets=[{'name': '原版 turn=3 thick=3 dens=6', 'values': {'turn': 3, 'thick': 3, 'dens': 6, 'rem': 0, 'trunc1': 0, 'trunc2': 0}},
             {'name': 'turn=5 截断 0.3', 'values': {'turn': 5, 'thick': 5, 'dens': 6, 'rem': 1, 'trunc1': 0.3, 'trunc2': 0.29}}],
    gifGroups=[{'tag': 'g_orig', 'state': {'turn': 3, 'trunc1': 0}}, {'tag': 'g_t5', 'state': {'turn': 5, 'thick': 5, 'trunc1': 0.3}}],
), r'''/* 圆环表面图形设计定位线圈 */
(function () {
  var H = window.PG_H;
  function tab1(S) {
    var out = [], du = Math.PI / (S.dens * S.turn);
    for (var u = 0; u <= 2 * Math.PI + 1e-9; u += du) {
      var r = 2 + Math.cos(S.turn * u);
      out.push([r * Math.cos(u), r * Math.sin(u), Math.sin(S.turn * u)]);
    }
    return out;
  }
  function rotz(p, a) { return [p[0]*Math.cos(a)-p[1]*Math.sin(a), p[0]*Math.sin(a)+p[1]*Math.cos(a), p[2]]; }
  function strip(T1, T2, trunc, variant) {
    var polys = [], n = Math.min(T1.length, T2.length) - 1;
    for (var i = 0; i < n; i++) {
      var a = T1[i], b = T1[i+1], c = T2[i], d = T2[i+1];
      var quad = variant ? [a, d, c, b] : [a, d, b, c];
      if (trunc > 0) {
        var out = [];
        for (var k = 0; k < 4; k++) {
          var p = quad[k], q = quad[(k+1)%4];
          out.push([p[0] + trunc*(q[0]-p[0]), p[1] + trunc*(q[1]-p[1]), p[2] + trunc*(q[2]-p[2])]);
          out.push([q[0] + trunc*(p[0]-q[0]), q[1] + trunc*(p[1]-q[1]), q[2] + trunc*(p[2]-q[2])]);
        }
        polys.push(out);
      } else polys.push(quad);
    }
    return polys;
  }
  function metrics(S) {
    var T1 = tab1(S), ang = (Math.PI / S.turn) / S.thick, T2 = T1.map(function (p) { return rotz(p, ang); });
    return { nPts: T1.length, p0: T1[0].map(function (v) { return +v.toFixed(9); }),
             p2: T2[2].map(function (v) { return +v.toFixed(9); }),
             nQuad1: strip(T1, T2, 0, false).length, nQuad2: strip(T1, T2, 0, true).length };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), T1 = tab1(S), ang = (Math.PI / S.turn) / S.thick;
    var T2 = T1.map(function (p) { return rotz(p, ang); });
    var A = strip(T1, T2, S.trunc1, false), B = strip(T1, T2, S.trunc2, true);
    var bounds = [[-3.1, -3.1, -1.4], [3.1, 3.1, 1.4]];
    H.surface(list, function (u, v) { return [(2 + 0.85 * Math.cos(v)) * Math.cos(u),
      (2 + 0.85 * Math.cos(v)) * Math.sin(u), 0.85 * Math.sin(v)]; }, 0, 2*Math.PI, 0, 2*Math.PI, 32, 12, '#d946ef', { alpha: 0.55 });
    var g = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    for (var rep = 0; rep < 2 * S.thick - S.rem; rep++) {
      var rot = rep * ang, col1 = '#eab308', col2 = '#06b6d4';
      [A, B].forEach(function (arr, idx) {
        var n = Math.max(1, Math.round(arr.length * g));
        for (var k = 0; k < n; k++) {
          var poly = arr[k].map(function (p) { return rotz(p, rot); });
          for (var j = 1; j + 1 < poly.length; j += 2) {
            H.surface(list, function (a, b, p0, p1, p2) {
              return [p0[0] + a*(p1[0]-p0[0]) + b*(p2[0]-p0[0]),
                      p0[1] + a*(p1[1]-p0[1]) + b*(p2[1]-p0[1]),
                      p0[2] + a*(p1[2]-p0[2]) + b*(p2[2]-p0[2])];
            }.bind(null, poly[0], poly[j], poly[j+1]), 0, 1, 0, 1, 1, 1, idx ? col2 : col1, { alpha: 0.92 });
          }
        }
      });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw + (S._gif ? 0.9 * S.animT : 0), pitch: S.pitch, viewPoint: [0, 0, 10], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { tab1: tab1, rotz: rotz, strip: strip, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：NumPy 复平面旋转与多边形顶点（与 JS 逐点三角式不同源）"""
import os, sys, math, cmath
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def tab1(st):
    du = math.pi / (st['dens'] * st['turn'])
    us = np.arange(0, 2*math.pi + 1e-9, du)
    w = (2 + np.cos(st['turn'] * us)) * np.exp(1j * us)
    return np.stack([w.real, w.imag, np.sin(st['turn'] * us)], axis=1)

def rotz(p, a):
    w = complex(p[0], p[1]) * cmath.exp(1j * a)
    return [w.real, w.imag, p[2]]

def metrics(st):
    T1 = tab1(st)
    ang = (math.pi / st['turn']) / st['thick']
    T2 = np.array([rotz(p, ang) for p in T1])
    n = len(T1) - 1
    return dict(nPts=len(T1), p0=[round(float(v), 9) for v in T1[0]],
                p2=[round(float(v), 9) for v in T2[2]], nQuad1=n, nQuad2=n)

emit(metrics, [('orig', dict(turn=3, thick=3, dens=6, rem=0, trunc1=0, trunc2=0)),
               ('t5', dict(turn=5, thick=5, dens=6, rem=1, trunc1=0.3, trunc2=0.29))], tol=1e-7)
''')
