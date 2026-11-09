# -*- coding: utf-8 -*-
"""
build_merged_views.py —— 把两份实验数据幂等注入《3D 等轴 + 2D 相图 · 合并总页》

输入（同目录）
--------------
  egg_phase_fit.json      2D 蛋形拟合 / α 扫描 / 散点 / z-nullcline（exp_egg_phase_boundary.py 产出）
  aizawa_3d_shell.json    3D 壳 Ro/Ri、包含率、JS/Python 基准（exp_aizawa_3d_shell.py 产出）

输出
----
  就地更新 AAA_3D等轴与2D相图_合并总页.html 的
  <script id="mdata" type="application/json"> ... </script> 块。

幂等：用正则定位整个 mdata 块整体替换，可反复运行；不改动模板其余部分。
页面里的 RK4 / 蛋形曲线 / 壳求交全部由 JS 实时重算，注入的只是拟合结果与对照数据。
"""
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FIT = os.path.join(HERE, 'egg_phase_fit.json')
SHELL = os.path.join(HERE, 'aizawa_3d_shell.json')
PAGE = os.path.join(HERE, 'AAA_3D等轴与2D相图_合并总页.html')
CASES = ('shot1', 'shot3', 'default')

PAT = re.compile(
    r'(<script id="mdata" type="application/json">)(.*?)(</script>)',
    re.S,
)


def build():
    fit = json.load(io.open(FIT, encoding='utf-8'))
    sh = json.load(io.open(SHELL, encoding='utf-8'))
    cases = {}
    for k in CASES:
        f, s = fit[k], sh['cases'][k]
        nz, nr = f['nullcline']
        e = f['egg_fit']
        cases[k] = {
            # ---- 2D 相图 ----
            'b': f['b'], 'd': f['d'],
            'z_range': f['z_range'], 'r_range': f['r_range'],
            'slice': f['slice'],
            'egg': {'z0': e['z0']},
            'egg_fit': {q: e[q] for q in ('z0', 'alpha_deg', 'rms', 'rms_rel', 'max')},
            'ellipse_fit': f['ellipse_fit'],
            'ncl': [nz[::4], nr[::4]],          # z-nullcline 抽稀，仅用于图层显示
            'scatter': f['scatter'],             # Python 基准备份；页面散点由 RK4 实时算
            'env': e['env'],                     # 外包络点
            'env_box': f['env_box'],
            'alpha_scan': f['alpha_scan'],
            'scan_best': f['scan_best'],
            'alpha_crit_deg': f['alpha_crit_deg'],
            # ---- 3D 壳 / 包含率 ----
            'cov': s['cov'],
            'cov_env': s['cov_env'],
            'env_ctr': s['env_ctr'], 'env_Ro': s['env_Ro'], 'env_Ri': s['env_Ri'],
            'js_baseline': s['js_baseline'],
        }
    return {
        '_meta': {
            'page': '3D 等轴 + 2D (z,r) 相图 · 合并总页',
            'rule': 'SOUL 铁律 244：等轴=R 正交 + 单一 sc，xyz 1:1:1 与视角无关；'
                    '等角只是默认相机 yaw=45° / pitch=arcsin(1/sqrt(3))',
            'rk4': '90_js.html L1512 逐字复现，DT=0.02，2600 瞬态 + 24000 步每 3 点',
            'note': '左右两栏共用同一条 JS 实时积分的 RK4 轨迹；'
                    'scatter / js_baseline 仅供与 Python 逐点核对',
        },
        'cases': cases,
        'quadratic': fit['_quadratic_check'],
        'bridge': fit['_nullcline_bridge'],
        'shape': fit['_shape_distance'],
    }


def main():
    data = build()
    s = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    assert '</script' not in s.lower(), 'JSON 里出现 </script>，会截断页面'

    h = io.open(PAGE, encoding='utf-8').read()
    m = PAT.search(h)
    assert m is not None, '找不到 mdata 数据块'
    assert PAT.search(h, m.end()) is None, 'mdata 数据块不唯一'

    out = h[:m.start()] + m.group(1) + s + m.group(3) + h[m.end():]
    io.open(PAGE, 'w', encoding='utf-8').write(out)

    print('注入完成：%d 字符 JSON，HTML %d → %d 字符' % (len(s), len(h), len(out)))
    for k in CASES:
        c = data['cases'][k]
        print('  %-8s b=%.3f d=%.1f  α_fit=%.2f°  α_crit=%.2f°  '
              '壳内=%.2f%%  scan=%d  ncl=%d  baseline=%d'
              % (k, c['b'], c['d'], c['egg_fit']['alpha_deg'],
                 c['alpha_crit_deg'], c['cov']['pct_inside'],
                 len(c['alpha_scan']), len(c['ncl'][0]), len(c['js_baseline'])))


if __name__ == '__main__':
    main()
