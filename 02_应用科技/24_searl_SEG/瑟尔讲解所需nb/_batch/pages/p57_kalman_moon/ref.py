# -*- coding: utf-8 -*-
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
