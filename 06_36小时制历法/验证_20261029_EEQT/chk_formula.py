# -*- coding: utf-8 -*-
"""独立复算 EEQT 的三条性质，不引用原页面代码。"""
import numpy as np

def phi(q, p):
    """phi_q(p) = ((1-q^2) p + 2(1+q.p) q) / (1+q^2+2 q.p)"""
    q2 = np.dot(q, q)
    qp = p @ q                      # p: (M,3)
    num = (1 - q2) * p + 2 * (1 + qp)[:, None] * q[None, :]
    den = 1 + q2 + 2 * qp
    return num / den[:, None]

rng = np.random.default_rng(20261021)
M = 200000
# 均匀球面点
v = rng.normal(size=(M, 3)); p = v / np.linalg.norm(v, axis=1, keepdims=True)

print("=" * 66)
print("性质 1：保范（球面 -> 球面）")
worst = 0.0
for eps in [0.0, 0.05, 0.3, 0.71, 0.9, 0.99]:
    n = np.array([0.3, -0.5, 0.81]); n /= np.linalg.norm(n)
    out = phi(eps * n, p)
    err = np.abs(np.linalg.norm(out, axis=1) - 1).max()
    worst = max(worst, err)
    print(f"  eps={eps:<5} max|‖φ‖-1| = {err:.3e}")
print(f"  >>> 全局最大偏差 {worst:.3e}")

print("=" * 66)
print("性质 2：两极不动 φ(±n) = ±n")
for eps in [0.05, 0.5, 0.9]:
    n = np.array([0.0, 0.0, 1.0])
    for s in (+1, -1):
        out = phi(eps * n, np.array([[0., 0., s]]))[0]
        print(f"  eps={eps} {'+' if s>0 else '-'}n -> {out}  dev={np.linalg.norm(out-np.array([0,0,s])):.3e}")

print("=" * 66)
print("性质 3：在 +n 处 Jacobian 各向同性，收缩因子 rho=(1-e)/(1+e)")
def jac_at(q, p0, h=1e-6):
    """数值 Jacobian（切空间 3x3，再用 n 的正交基取 2x2）"""
    e1 = np.array([1., 0., 0.]); e2 = np.array([0., 1., 0.])
    f0 = phi(q, p0[None, :])[0]
    J = np.zeros((3, 3))
    for k, ek in enumerate([e1, e2, np.array([0., 0., 1.])]):
        fp = phi(q, (p0 + h * ek)[None, :])[0]
        J[:, k] = (fp - f0) / h
    return J

n = np.array([0., 0., 1.])
# 构造与 n 正交的两个方向
u = np.array([1., 0., 0.]); w = np.array([0., 1., 0.])
print(f"  {'eps':<6}{'rho 理论':<14}{'J 特征值(切向)':<30}{'各向异性':<12}")
for eps in [0.05, 0.2, 0.5, 0.8, 0.95]:
    q = eps * n
    J = jac_at(q, n)
    # 切向 2x2 子块
    Jt = np.array([[J[0, 0], J[0, 1]], [J[1, 0], J[1, 1]]])
    ev = np.linalg.eigvals(Jt)
    rho = (1 - eps) / (1 + eps)
    aniso = np.abs(np.abs(ev).max() - np.abs(ev).min()) / abs(rho)
    print(f"  {eps:<6}{rho:<14.6f}{str(np.round(ev.real, 6)):<30}{aniso:<12.2e}")

print("=" * 66)
print("性质 3b：任意 q 方向、任意基点 -> 收缩仍各向同性（随机抽 5 组）")
for _ in range(5):
    vv = rng.normal(size=3); nn = vv / np.linalg.norm(vv)
    eps = rng.uniform(0.1, 0.9)
    a = rng.normal(size=3); a -= a @ nn / (nn @ nn) * nn; a /= np.linalg.norm(a)
    b = np.cross(nn, a)
    p0 = nn.copy()
    J = jac_at(eps * nn, p0)
    Jt = np.array([[a @ J @ a, a @ J @ b], [b @ J @ a, b @ J @ b]])
    ev = np.linalg.eigvals(Jt); rho = (1 - eps) / (1 + eps)
    print(f"  eps={eps:.3f}  rho={rho:.6f}  |ev|={np.round(np.abs(ev),6)}  相对各向异性={abs(np.abs(ev).max()-np.abs(ev).min())/rho:.2e}")

print("=" * 66)
print("附加：概率权重 p_i(r) 是否归一")
def probs(ns, r, eps):
    d = ns @ r
    num = 1 + eps**2 + 2 * eps * d
    return num / (len(ns) * (1 + eps**2))
for eps in [0.0, 0.3, 0.7, 1.0]:
    ns = np.array([[1., 0, 0], [-1., 0, 0], [0, 1., 0], [0, -1., 0]])
    r = np.array([0.3, -0.5, 0.81]); r /= np.linalg.norm(r)
    pp = probs(ns, r, eps)
    print(f"  eps={eps}  sum p_i = {pp.sum():.15f}   min p_i = {pp.min():.6f}")
