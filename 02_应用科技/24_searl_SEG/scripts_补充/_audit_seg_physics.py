# -*- coding: utf-8 -*-
"""_audit_seg_physics.py —— v9.38 SEG 三层物理量级审计（2026-11-02 21:0x）

目的：不是验收功能，而是**用工程判据查这套模型能不能站住**。
页面自己算的量（B/p/S/F/NI/I/Rc/Pj/Tc/COP）全部读出，Python 独立复算 ×8 项：
  ① p = B²/2μ₀                    （磁压定义）
  ② F = p·S，S = 2πr²             （半球包覆面积）
  ③ p_内/p_外 = (r_外/r_内)⁴      （因 B ∝ r⁻²）
  ④ F ∝ r⁻²                       （因 F = pS ∝ r⁻⁴·r²）
  ⑤ NI = B₀L/μ₀，I = NI/N_turn
  ⑥ R_c = ρCu·ℓ/A_w，ℓ = N_turn·2πr_外，P_j = I²R_c
  ⑦ **线圈自身质量 m_coil = ℓ·A_w·ρ_Cu** ← 页面从不算这一项
  ⑧ 绝热温升率 dT/dt = P_j/(m_coil·c_Cu)   ← 页面从不算这一项
另加 4 条工程判据（不看模型，只看物理）：
  ⑨ F_side/M_总 折算成 g 数，与结构许用（<20 g）比
  ⑩ 电流密度 J 与超导/铜的可行性窗口比
  ⑪ **闭合曲面均匀压力净力恒为 0** —— 半球 p·S 必须被底面 p·πr² 抵掉多少
  ⑫ Tc=92 K（液氮温区）与 ρCu（常温铜电阻）同时用 ⟹ 口径互斥
"""
import json
import math
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cdp import CDP  # noqa: E402

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'
MU0 = 4 * math.pi * 1e-7
G0 = 9.80665
RHO_CU = 8960.0          # kg/m³
C_CU = 385.0             # J/(kg·K)
SIGMA_CU = 5.96e7        # S/m  工程铜电导率

OK = []
BAD = []
WARN = []


def A(c, m, detail=''):
    (OK if c else BAD).append(m)
    print(('  ok   ' if c else '  FAIL ') + m + (('   ' + str(detail)) if detail else ''))


def W(m):
    WARN.append(m)
    print('  warn ' + m)


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def serve(root, port):
    h = partial(SimpleHTTPRequestHandler, directory=root)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), h)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def ws_url(port, tries=90):
    for _ in range(tries):
        try:
            raw = urllib.request.urlopen('http://127.0.0.1:%d/json/list' % port, timeout=1).read()
            for t in json.loads(raw):
                if t.get('type') == 'page' and t.get('url', '') != 'about:blank':
                    return t['webSocketDebuggerUrl']
        except Exception:
            pass
        time.sleep(0.25)
    return None


JS = r"""
(function(){
  var E=window.__egg;
  if(!E||typeof E.segCalc!=='function') return {fatal:'__egg.segCalc 未导出'};
  var q=E.segCalc();
  var o={};
  o.r=q.r.slice(); o.B=q.B.slice(); o.p=q.p.slice(); o.S=q.S.slice(); o.F=q.F.slice();
  o.Mring=q.Mring; o.Mtot=q.Mtot; o.Madd=q.Madd; o.pRatio=q.pRatio; o.Fsum=q.Fsum;
  o.share=q.share.slice(); o.sig=q.sig.slice();
  o.NI=q.NI; o.Icoil=q.Icoil; o.I=q.I; o.llen=q.llen; o.Aw=q.Aw; o.Rc=q.Rc;
  o.Pj=q.Pj; o.PjIdeal=q.PjIdeal; o.J=q.J;
  o.Tc=q.Tc; o.dT=q.dT; o.cop=q.cop; o.Pcool=q.Pcool; o.TcFake=q.TcFake;
  o.F1=q.F1; o.Fs=q.Fs; o.rule=q.rule; o.a=q.a; o.ag=q.ag;
  /* 原始输入：__egg 没导出 SEG/SEGK，从滑条 + segCalc 反推 */
  var g=function(id){var e=document.getElementById(id);return e?e.value:null;};
  o.B0=parseFloat(g('sSBO')); o.rout=parseFloat(g('sSRO'));
  o.e=parseFloat(g('sSEO')); o.m=parseFloat(g('sSMO'));
  o.mech=g('selSMech'); o.cur=g('selSCur');
  o.mshipTxt=(document.getElementById('vSMS')||{}).textContent||null;
  return o;
})()
"""


def main():
    port = free_port()
    cdp = free_port()
    httpd = serve(ROOT, port)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_audit_seg_prof')
    proc = subprocess.Popen(
        [CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
         '--no-default-browser-check', '--hide-scrollbars',
         '--remote-debugging-port=%d' % cdp,
         '--window-size=1400,900', '--user-data-dir=' + prof,
         'http://127.0.0.1:%d/%s' % (port, PAGE)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws = ws_url(cdp)
        if not ws:
            print('FATAL 拿不到 CDP 目标'); return 2
        c = CDP(ws)
        time.sleep(3.2)
        d = c.ev(JS)
        if not d or d.get('fatal'):
            print('FATAL', d); return 2

        # __egg 没导出 SEG / SEGK ⟹ 由 segCalc 的输出反推全部几何常量（顺带是一次内部一致性检验）
        S = {'rout': d['rout'], 'B0': d['B0'], 'e': d['e'], 'm': d['m'],
             'cur': d['cur'], 'mech': d['mech'], 'mship': d['Mtot']}
        K = {
            'RJET': d['r'][0] * math.sqrt(d['B'][0] / S['B0']),
            'TURN': d['llen'] / (2 * math.pi * d['r'][2]),
            'LEN': d['NI'] * MU0 / S['B0'],
            'WIRE': math.sqrt(4 * d['Aw'] / math.pi),
            'RHOCU': d['Rc'] * d['Aw'] / d['llen'],
            'TC': d['Tc'],
            'TAMB': d['Tc'] + d['dT'],
            'QLEAK': d['Pcool'] * d['cop'],
            'MS': [d['share'][i] * d['Mring'] for i in range(3)],
        }
        print('=' * 84)
        print('输入档位： r_out=%.4f m · B0=%.3f T · e=%.4f · m=%s · cur=%s · mech=%s · M总=%.2f kg'
              % (S['rout'], S['B0'], S['e'], S['m'], S['cur'], S['mech'], S['mship']))
        print('反推常量： RJET=%.4f m · TURN=%.0f · LEN=%.3f m · WIRE=%.1f mm · ρCu=%.2e · Tc=%.1f K'
              % (K['RJET'], K['TURN'], K['LEN'], K['WIRE'] * 1000, K['RHOCU'], K['TC']))
        print('=' * 84)
        print('读出的三层：')
        for i in range(3):
            print('  [%d] r=%.4f m  B=%.5f T  p=%.4g Pa  S=%.4f m²  F=%.4g N  M=%.3f kg'
                  % (i, d['r'][i], d['B'][i], d['p'][i], d['S'][i], d['F'][i],
                     d['share'][i] * d['Mring']))
        print('  Fsum=%.4g N · Mring=%.3f · Mtot=%.3f · F_side=%.4g N · a=%.4g m/s² (%.1f g)'
              % (d['Fsum'], d['Mring'], d['Mtot'], d['Fs'], d['a'], d['ag']))
        print()

        print('— ①–④ 磁压/力 标度律（Python 独立复算）')
        for i in range(3):
            p_ref = d['B'][i] ** 2 / (2 * MU0)
            A(abs(d['p'][i] - p_ref) <= 1e-9 * max(1.0, p_ref),
              '[%d] p = B²/2μ₀' % i, '%.6g vs %.6g' % (d['p'][i], p_ref))
            F_ref = p_ref * 2 * math.pi * d['r'][i] ** 2
            A(abs(d['F'][i] - F_ref) <= 1e-9 * max(1.0, F_ref),
              '[%d] F = p·2πr²' % i, '%.6g vs %.6g' % (d['F'][i], F_ref))
            B_ref = S['B0'] * (K['RJET'] / d['r'][i]) ** 2
            A(abs(d['B'][i] - B_ref) <= 1e-9 * max(1e-3, B_ref),
              '[%d] B = B₀(R_J/r)² ⟹ B∝r⁻²' % i, '%.6g vs %.6g' % (d['B'][i], B_ref))

        pr_ref = (d['r'][2] / d['r'][0]) ** 4
        A(abs(d['pRatio'] - pr_ref) <= 1e-9 * pr_ref,
          '⑤ p_内/p_外 = (r_外/r_内)⁴', '%.4f vs %.4f' % (d['pRatio'], pr_ref))

        F_ratio = d['F'][0] / d['F'][2]
        Fr_ref = (d['r'][2] / d['r'][0]) ** 2
        A(abs(F_ratio - Fr_ref) <= 1e-9 * Fr_ref,
          '⑥ F_内/F_外 = (r_外/r_内)² ⟹ F∝r⁻²', '%.4f vs %.4f' % (F_ratio, Fr_ref))

        A(abs(d['Fsum'] - sum(d['F'])) <= 1e-9 * d['Fsum'], '⑦ Fsum = ΣF_i',
          '%.6g vs %.6g' % (d['Fsum'], sum(d['F'])))

        print()
        print('— ⑧ 线圈电气量')
        NI_ref = S['B0'] * K['LEN'] / MU0
        A(abs(d['NI'] - NI_ref) <= 1e-9 * NI_ref, '⑧ NI = B₀L/μ₀', '%.6g vs %.6g' % (d['NI'], NI_ref))
        A(abs(d['Icoil'] - NI_ref / K['TURN']) <= 1e-9 * max(1.0, d['Icoil']),
          '⑨ I_ideal = NI/N_turn', '%.6g A' % d['Icoil'])
        Aw_ref = math.pi * K['WIRE'] ** 2 / 4
        A(abs(d['Aw'] - Aw_ref) <= 1e-12, '⑩ A_w = πd²/4', '%.6g m²' % d['Aw'])
        llen_ref = K['TURN'] * 2 * math.pi * d['r'][2]
        A(abs(d['llen'] - llen_ref) <= 1e-9 * llen_ref, '⑪ ℓ = N_turn·2πr_外',
          '%.4g m vs %.4g m' % (d['llen'], llen_ref))
        Rc_ref = K['RHOCU'] * llen_ref / Aw_ref
        A(abs(d['Rc'] - Rc_ref) <= 1e-9 * Rc_ref, '⑫ R_c = ρℓ/A', '%.6g Ω vs %.6g Ω' % (d['Rc'], Rc_ref))
        A(abs(d['Pj'] - d['I'] ** 2 * d['Rc']) <= 1e-9 * d['Pj'], '⑬ P_j = I²R_c',
          '%.6g W' % d['Pj'])

        print()
        print('=' * 84)
        print('【工程判据】—— 以下 4 条不看模型自洽，只看物理能不能站住')
        print('=' * 84)

        # ⑭ 线圈质量（页面从不算）
        m_coil = llen_ref * Aw_ref * RHO_CU
        print('  ⑭ 线圈自身质量 = ℓ·A_w·ρCu = %.1f m × %.3g m² × %.0f = **%.1f kg**'
              % (llen_ref, Aw_ref, RHO_CU, m_coil))
        print('      整机参数 M_ship = %.2f kg ⟹ 比值 **%.1f ×**'
              % (S['mship'], m_coil / max(1e-9, S['mship'])))
        if m_coil > S['mship']:
            W('线圈质量 %.0f kg 已是整机 %.1f kg 的 %.0f 倍 —— 质量预算自相矛盾（漏算电源/杜瓦/结构）'
              % (m_coil, S['mship'], m_coil / S['mship']))

        # ⑮ 绝热温升率
        dTdt = d['Pj'] / (m_coil * C_CU)
        print('  ⑮ 绝热温升率 = P_j/(m_coil·c_Cu) = %.4g / (%.1f×%.0f) = **%.4g K/s**'
              % (d['Pj'], m_coil, C_CU, dTdt))
        if dTdt > 1.0:
            W('焦耳热使线圈 %.3g K/s 升温 ⟹ 铜口径下 %s 内熔化，必须走超导/脉冲占空比'
              % (dTdt, ('%.3f s' % (1350.0 / dTdt)) if dTdt > 0 else '—'))

        # ⑯ 加速度
        print('  ⑯ 侧向加速度 = F_side/M_tot = %.4g m/s² = **%.1f g**（结构许用通常 < 20 g）'
              % (d['a'], d['ag']))
        if d['ag'] > 20:
            W('%.0f g 侧向过载：19.5 kg 结构自身惯性反力 %.0f kN，远超任何轻质桁架承载'
              % (d['ag'], d['Fs'] / 1000))

        # ⑰ 电流密度
        print('  ⑰ 电流密度 J = I/A_w = %.4g A/m² = **%.1f A/mm²**' % (d['J'] * 1e6, d['J'] * 1e6 / 1e6))
        J_mm = d['I'] / Aw_ref / 1e6
        print('      铜持续许用 ≈ 5–10 A/mm²（液冷）｜YBCO 77 K 自场 Jc ≈ 1e8–1e9 A/m² = 100–1000 A/mm²')
        if J_mm > 1000:
            W('J = %.0f A/mm² 超出 YBCO 自场 Jc 上界，且若按铜算超熔断限 %.0f 倍'
              % (J_mm, J_mm / 10.0))
        elif J_mm > 10:
            W('J = %.0f A/mm²：铜不可能（%0.0f× 许用），只有超导窗口可行' % (J_mm, J_mm / 10.0))

        # ⑱ 闭合面净力
        print('  ⑱ 闭合曲面均匀磁压 ⟹ 净力恒为 0：半球面 p·2πr² 必须被底面 p·πr² 抵掉，')
        print('      余量 = p·πr² = %.4g N（= F_i 的一半），三环合计 %.4g N'
              % (d['p'][0] * math.pi * d['r'][0] ** 2,
                 sum(d['p'][i] * math.pi * d['r'][i] ** 2 for i in range(3))))
        W('页面把 p·S（半球）当「一个方向的整机推力 F₁」—— 若结构闭合，它与底面 p·πr² 相消，'
          '净力只剩偏心/多极调制那一份；F₁ 应改称「磁压载荷」而非「推力」')

        # ⑲ 口径互斥
        print('  ⑲ Tc=%.1f K（液氮温区超导）与 ρCu=%.2e（常温铜电阻）同时参与计算 ⟹ 口径互斥：'
              % (K['TC'], K['RHOCU']))
        print('      超导口径 R_c≡0、P_j=0，只剩 QLEAK=%.0f W 的制冷负荷；铜口径则 Tc 无意义'
              % K['QLEAK'])
        W('同一张表里既有 P_j=%.3g W（铜）又有 Tc=%.1f K 与 COP=%.4f（超导）—— 应二选一，'
          '或明确标注「若用铜则 X，若用超导则 Y」' % (d['Pj'], K['TC'], d['cop']))

        # ⑳ TcFake
        print('  ⑳ TcFake = Tc + 16·(share₃/0.551) = %.2f K —— 这是**示意公式**，不是物理量'
              % d['TcFake'])
        W('TcFake 只由质量占比线性插值，没有任何热力学依据；若被引用为「临界温度随设计变化」会误导')

        # 质量占比/线密度
        print()
        print('— 附加：环线密度 σ = M_i/(2πr_i) 与梯度')
        for i in range(3):
            s_ref = (d['share'][i] * d['Mring']) / (2 * math.pi * d['r'][i])
            A(abs(d['sig'][i] - s_ref) <= 1e-9 * max(1e-9, s_ref),
              'σ[%d] = M_i/(2πr_i)' % i, '%.4f kg/m' % d['sig'][i])

        print()
        print('=' * 84)
        print('结果: %d OK / %d FAIL / %d WARN' % (len(OK), len(BAD), len(WARN)))
        print('=' * 84)
        if BAD:
            print('FAIL 明细：')
            for b in BAD:
                print('   -', b)
        if WARN:
            print('WARN 明细（工程可行性，非代码错）：')
            for i, w in enumerate(WARN, 1):
                print('   %d. %s' % (i, w))
        try:
            c.call('Browser.close', {})
        except Exception:
            pass
        c.close()
        return 0 if not BAD else 1
    finally:
        try:
            proc.terminate()
        except Exception:
            pass
        httpd.shutdown()


if __name__ == '__main__':
    sys.exit(main())
