# -*- coding: utf-8 -*-
"""§9「与 koilon 双环磁帆的拓扑对照」离线真算 + 幂等注入。

口径（SOUL 铁律 53 / 248 / 249）：
  * 本脚本只做量级真算，不做 MHD 平衡求解；所有数都标明来源与单位。
  * 两页对照是「同一套几何语言、两种相反用途」的类比，不是物理等价。
  * 输入参数全部取自两页已写明的现算值，不新拟合、不手填：
      - koilon Ⅲ 页：R1=1e4 m、kR=1.6、R_mp 单环 69 km / 双环同向 84 km /
        109 km (kR=2.5) / 反向会切 6 km、推力 0.6 N；V=4e5 m/s、rho=6e-21 kg/m^3。
      - 合并总页 §7/§8：R0=3 m（对照用 ITER 量级）、A≈1.34、B=5 T、T=10 keV。
      - v9 Ⅷ 八-2：v_D = 2T/(qBR)；八-3：∮B_p·dl = mu0 I_p。
输出 ring_gap_compare.json，并幂等注入 <script id="t9"> 到合并总页。

用法： python exp_ring_gap_compare.py            # 只算 + 写 JSON
       python exp_ring_gap_compare.py --inject  # 算 + 幂等注入 HTML
"""
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, 'AAA_3D等轴与2D相图_合并总页.html')
OUT = os.path.join(HERE, 'ring_gap_compare.json')
BID = 't9'

MU0 = 4.0 * math.pi * 1e-7
QE = 1.602e-19
M_D = 3.344e-27
M_E = 9.109e-31


def calc():
    # ① 尺度：koilon Ⅲ 页现算值 vs 托卡马克 R0
    R1, kR = 1e4, 1.6
    R2 = kR * R1
    rmp_single, rmp_double, rmp_double25, rmp_cusp = 69e3, 84e3, 109e3, 6e3
    R0, A = 3.0, 1.34
    a = R0 / A
    scale = {
        'R1': R1, 'R2': R2, 'kR': kR,
        'rmp_single': rmp_single, 'rmp_double': rmp_double,
        'rmp_double25': rmp_double25, 'rmp_cusp': rmp_cusp,
        'R0': R0, 'A': A, 'a': a,
        'ratio_dimensionless': rmp_double / R0,
        'gap_double': rmp_double - R2,
        'gap_cusp': rmp_cusp - R2,
        'sail_ratio': rmp_double / R2,
        'note': 'R_mp 与 R0 差 %.2g 倍；反向会切时 R_mp < R2，泡壁缩到环内，夹层不存在' % (rmp_double / R0),
    }

    # ② 压强：磁帆驻点动压 vs 聚变等离子体动压
    rho, V = 6e-21, 4e5
    q_sail = rho * V * V
    n, TkeV = 1e20, 10.0
    p_fus = 2.0 * n * TkeV * 1e3 * QE
    B0, B = 1e-5, 5.0
    pmag_sail = B0 * B0 / (2 * MU0)
    pmag_tok = B * B / (2 * MU0)
    rho_dense = 1.67e-16
    pressure = {
        'rho': rho, 'V': V, 'q_sail': q_sail,
        'n': n, 'TkeV': TkeV, 'p_fus': p_fus,
        'ratio': p_fus / q_sail,
        'ratio_dense': p_fus / (rho_dense * V * V),
        'B0': B0, 'pmag_sail': pmag_sail,
        'B': B, 'pmag_tok': pmag_tok,
        'beta_pct': 100.0 * p_fus / pmag_tok,
        'note': '挡得住星际风 ≠ 挡得住等离子体；即便取分子云核密度仍差 1e10 量级',
    }

    # ③ 磁镜损失锥 f_loss = 1 - sqrt(1 - 1/Rm)
    def loss(Rm):
        return 1.0 - math.sqrt(1.0 - 1.0 / Rm)
    rows = [{'Rm': R, 'f_loss': loss(R),
             'theta_lc_deg': math.degrees(math.asin(1.0 / math.sqrt(R))),
             'f_trapped': math.sqrt(1.0 - 1.0 / R)}
            for R in (2, 4, 10, 50, 100)]
    mirror = {
        'rows': rows,
        'R_need_1pct': 1.0 / (1.0 - (1.0 - 0.01) ** 2),
        'formula': 'f_loss = 1 - sqrt(1 - 1/R_m)，sin^2(theta_c) = 1/R_m（各向同性速度分布）',
        'note': '磁镜是开放系统；碰撞散射最终把粒子送进损失锥，另有损失锥不稳定与 1/nu 输运',
    }

    # ④ 无旋转变换时的漂移（v9 八-2 公式复算）
    drows = []
    for Tk in (1.0, 10.0, 20.0):
        TJ = Tk * 1e3 * QE
        vD = 2.0 * TJ / (QE * B * R0)
        drows.append({'TkeV': Tk, 'vD': vD, 'sep2vD': 2 * vD,
                      't_1m_s': 1.0 / (2 * vD), 't_1m_ms': 1000.0 / (2 * vD)})
    drift = {'B': B, 'R0': R0, 'rows': drows,
             'formula': 'v_D = 2T/(qBR)，电荷分离速度 2v_D（v9 八-2）',
             'note': 'iota=0 时纯环向场，10 keV / 5 T / 3 m 下 0.375 ms 横穿 1 m'}

    # ⑤ 双面壁面积（同心圆筒近似）
    def wall(ratio):
        return {'ratio': ratio, 'outer_over_inner': ratio,
                'total_over_inner': 1.0 + ratio}
    walls = {'thin': wall(1.1), 'sail': wall(rmp_double / R2),
             'formula': 'A_out/A_in = R_out/R_in；总壁面积 / 单内壁 = 1 + R_out/R_in',
             'note': '薄间隙 2.10 倍；磁帆比例 6.25 倍。球托的设计方向是扔掉内侧组件，与此相反'}

    # ⑥ 回旋半径：为什么「壁」不是镜子
    def gyro(m):
        v = math.sqrt(2 * TkeV * 1e3 * QE / m)
        rhoL = m * v / (QE * B)
        wc = QE * B / m
        Tc = 2 * math.pi / wc
        return {'v': v, 'rhoL': rhoL, 'rhoL_mm': rhoL * 1e3,
                'fc': wc / (2 * math.pi), 'Tc': Tc}
    gD, gE = gyro(M_D), gyro(M_E)
    t_drift = 1000.0 / (2 * (2.0 * (TkeV * 1e3 * QE) / (QE * B * R0)))
    turns = (t_drift / 1000.0) / gD['Tc']
    gyroradius = {
        'D': gD, 'e': gE, 'B': B, 'TkeV': TkeV,
        'turns_in_drift': turns,
        'gap10cm_over_diameter': 0.1 / (2 * gD['rhoL']),
        'tauE_ref_s': 3.7, 'tauE_over_drift': 3.7 / (t_drift / 1000.0),
        'note': '带电粒子在壁上是注入/物理溅射，不是 180 度光学反射；禁锢靠磁力线不跑出去（iota != 0）',
    }

    check = {
        'f_loss_2': mirror['rows'][0]['f_loss'],
        't_1m_ms_10keV': drift['rows'][1]['t_1m_ms'],
        'rhoL_D_mm': gD['rhoL_mm'],
        'p_ratio': pressure['ratio'],
        'area_thin': walls['thin']['total_over_inner'],
        'scale_ratio': scale['ratio_dimensionless'],
    }

    return {
        '_meta': {
            'rule': 'SOUL 铁律 53（跨界只标类比）/ 248（先声明目标函数）/ 249（对照页默认不动原页）',
            'status': '几何代理与量级估算，不是 MHD 平衡 / 稳定性 / 输运结论',
            'inputs': 'koilon Ⅲ 页现算 R_mp 与 rho/V；合并总页 §7/§8 的 R0/A/B/T；v9 八-2/八-3 公式',
            'solvers_missing': ['Grad-Shafranov', 'VMEC/SIMSOPT', '场线追踪', '输运模型'],
            'sources': [
                'koilon 集成仿真台 Ⅲ 页 5297-5314（单环/双环/会切真算）',
                'koilon 集成仿真台 Ⅱ 页 4677（动量镜 T=rho*Aeff*V^2*2）',
                'koilon 集成仿真台 Ⅷ 八-2/八-3/八-5/八-6（漂移链、安培环路、镜面破缺、口径三分）',
                '合并总页 §7.4 三条硬边界 / §8.5 四条硬边界',
                'Phys. Plasmas 2017 doi:10.1063/1.5003359（磁镜 n*tau 距 breakeven 约 100 倍）',
                'IAEA FT/1-5（ST 电站 A=1.4 无中心螺线管，中心柱 30.2 MA）',
                'Nucl. Fusion 2022 doi:10.1088/1741-4326/ac71b6（EXL-50 无 CS，ECRH 50-150 kA）',
            ],
        },
        'scale': scale, 'pressure': pressure, 'mirror_loss': mirror,
        'drift': drift, 'wall': walls, 'gyro': gyroradius,
        'check': check,
    }


def inject(html_path, payload):
    with open(html_path, 'r', encoding='utf-8', newline='') as f:
        s = f.read()
    block = ('<script id="%s" type="application/json">%s</script>'
             % (BID, json.dumps(payload, ensure_ascii=False, separators=(',', ':'))))
    pat = re.compile(r'<script id="%s" type="application/json">.*?</script>' % BID, re.S)
    m = pat.search(s)
    if not m:
        raise SystemExit('ERROR: 页面缺少 <script id="t9"> 占位，请先写入 §9 HTML')
    s2 = pat.sub(lambda _: block, s, count=1)
    if s2 != s:
        with open(html_path, 'w', encoding='utf-8', newline='') as f:
            f.write(s2)
    return m.group(0), block, s == s2


def main():
    d = calc()
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    with open(OUT, 'r', encoding='utf-8') as f:
        json.load(f)
    print('wrote %s (%d B)' % (os.path.basename(OUT), os.path.getsize(OUT)))
    if '--inject' in sys.argv:
        old, new, same = inject(HTML, d)
        print('inject: old %d B -> new %d B, idempotent_same=%s'
              % (len(old), len(new), same))
        with open(HTML, 'r', encoding='utf-8') as f:
            chk = f.read()
        print('t9 blocks =', len(re.findall(r'<script id="t9"', chk)),
              '| §9 present =', '§9' in chk)
    c = d['check']
    print('check: f_loss(Rm=2)=%.6f  t_1m(10keV)=%.6f ms  rhoL(D+)=%.4f mm'
          % (c['f_loss_2'], c['t_1m_ms_10keV'], c['rhoL_D_mm']))
    print('check: p_fus/q_sail=%.4g  area_thin=%.4f  scale=%.4g'
          % (c['p_ratio'], c['area_thin'], c['scale_ratio']))


if __name__ == '__main__':
    main()
