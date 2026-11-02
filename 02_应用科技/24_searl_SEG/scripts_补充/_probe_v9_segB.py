# -*- coding: utf-8 -*-
"""_probe_v9_segB.py —— v9.28「SEG 三层磁压 / 方案 B·C 左栏数据窗」验收（老师 2026-11-02）

判据一律「Python 独立复算 vs 页面 JS」逐量对拍（不是让页面自己说自己对）：
  ① 卡片位置：在 #wres 正下方（top > wres.bottom）、不越右边界、页面无横向滚动
  ② 磁压 p=B²/2μ₀、B∝r⁻² ⟹ 内/外 = 81.0× 精确
  ③ 磁帆 F=p·S（S=2πr²）、Σ 三环与 Python 对拍
  ④ 质量 / 线密度 σ / 质量梯度 dσ/dr
  ⑤ 线圈：安匝 N·I=B₀L/μ₀、I、R=ρℓ/A、焦耳热 I²R、J
  ⑥ Tc / ΔT / 卡诺 COP / 制冷电功；示意项 TcFake（+16 K）
  ⑦ 🔴 侧推力判据：m=0 ⟹ 0；m≥2 且 e=0 ⟹ 精确 0；m=1 ⟹ F₁(1+e)；m≥2 ⟹ F₁·e·m/2
  ⑧ 机制切换 B ⟹ F₁=½B₀Ir_J，口径 doc 复现元宝 88.5 kN
  ⑨ 收起/展开：收起后高度≈标题栏、展开后 >200 px
"""
import functools
import http.server
import json
import math
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = '黄金极限蛋外鞘_呼吸渐变动画.html'

MU0 = 4 * math.pi * 1e-7
K = dict(RJET=0.1923, IDOC=4.6e5, TURN=200, LEN=0.30, WIRE=0.010, RHOCU=1.68e-8,
         TC=92.0, TAMB=300.0, QLEAK=50.0, MS=[4.25, 4.50, 10.75], NS=[12, 22, 32], G0=9.80665)


def ref(rout=0.9, B0=2.0, e=0.02, m=0, mech='C', cur='doc'):
    r = [rout / 3, rout * 2 / 3, rout]
    B = [B0 * (K['RJET'] / x) ** 2 for x in r]
    p = [b * b / (2 * MU0) for b in B]
    S = [2 * math.pi * x * x for x in r]
    F = [p[i] * S[i] for i in range(3)]
    sig = [K['MS'][i] / (2 * math.pi * r[i]) for i in range(3)]
    Mtot = sum(K['MS'])
    NI = B0 * K['LEN'] / MU0
    Icoil = NI / K['TURN']
    I = K['IDOC'] if cur == 'doc' else Icoil
    llen = K['TURN'] * 2 * math.pi * r[2]
    Aw = math.pi * K['WIRE'] ** 2 / 4
    Rc = K['RHOCU'] * llen / Aw
    Tc, dT = K['TC'], K['TAMB'] - K['TC']
    cop = Tc / dT
    F1 = sum(F) if mech == 'C' else 0.5 * B0 * I * K['RJET']
    mm = int(round(m))
    if mm <= 0:
        Fs = 0.0
    elif mm == 1:
        Fs = F1 * (1 + e)
    else:
        Fs = F1 * e * mm / 2
    return dict(r=r, B=B, p=p, S=S, F=F, sig=sig, Mtot=Mtot,
                pRatio=p[0] / p[2], Fsum=sum(F), share=[x / Mtot for x in K['MS']],
                grad1=(sig[1] - sig[0]) / (r[1] - r[0]),
                grad2=(sig[2] - sig[1]) / (r[2] - r[1]),
                NI=NI, Icoil=Icoil, I=I, llen=llen, Aw=Aw, Rc=Rc,
                Pj=I * I * Rc, J=I / Aw / 1e6, Tc=Tc, dT=dT, cop=cop,
                Pcool=K['QLEAK'] / cop, TcFake=Tc + 16 * ((K['MS'][2] / Mtot) / 0.551),
                F1=F1, Fs=Fs, a=Fs / Mtot, ag=Fs / Mtot / K['G0'])


JS = r"""
(function(){
  var out={ok:[],bad:[],num:{}};
  function A(c,m){(c?out.ok:out.bad).push(m);}
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  if(typeof E.seg!=='function') return {fatal:'__egg.seg 未导出'};
  var d=document.getElementById('sres'),w=document.getElementById('wres');
  if(!d) return {fatal:'#sres 不存在'};
  /* ① 位置/布局 */
  var rd=d.getBoundingClientRect(), rw=w.getBoundingClientRect();
  A(rd.top+1>=rw.bottom, '#sres 在 #wres 正下方（wres.bottom='+rw.bottom.toFixed(0)
    +' ≤ sres.top='+rd.top.toFixed(0)+'）');
  A(rd.right<=window.innerWidth+0.5, '#sres 不越右边界（right='+rd.right.toFixed(0)
    +' ≤ '+window.innerWidth+'）');
  A(document.body.scrollWidth<=document.body.clientWidth+1, '页面无横向滚动（'
    +document.body.scrollWidth+' ≤ '+document.body.clientWidth+'）');
  A(!d.classList.contains('off'), '默认展开');
  /* ②–⑦ 数值 */
  var g=E.seg();
  out.num=g;
  out.sliders={sSRO:+document.getElementById('sSRO').value,
               sSBO:+document.getElementById('sSBO').value,
               sSEO:+document.getElementById('sSEO').value,
               sSMO:+document.getElementById('sSMO').value,
               mech:document.getElementById('selSMech').value,
               cur:document.getElementById('selSCur').value};
  /* ⑦ 判据切换：逐档设值再读回 */
  var probe={};
  function shot(tag){var q=E.segCalc();probe[tag]={F1:q.F1,Fs:q.Fs,a:q.a,I:q.I,J:q.J,Pj:q.Pj};}
  E.setSeg('m',0); E.setSeg('e',0.02); shot('m0');
  E.setSeg('m',2); E.setSeg('e',0);    shot('m2e0');
  E.setSeg('m',1); E.setSeg('e',0);    shot('m1e0');
  E.setSeg('m',7); E.setSeg('e',0.02); shot('m7');
  E.setSeg('m',12); E.setSeg('e',1);   shot('m12e1');
  E.setSeg('mech','B'); E.setSeg('cur','doc');  shot('Bdoc');
  E.setSeg('cur','coil');                        shot('Bcoil');
  E.setSeg('mech','C'); E.setSeg('cur','doc');
  E.setSeg('m',0); E.setSeg('e',0.02);
  out.probe=probe;
  /* ⑨ 收起/展开 */
  var hOpen=d.getBoundingClientRect().height;
  E.setSegOpen(false);
  var hOff=d.getBoundingClientRect().height;
  E.setSegOpen(true);
  var hBack=d.getBoundingClientRect().height;
  out.fold={open:hOpen,off:hOff,back:hBack};
  A(hOff<hOpen-40, '收起后高度塌成标题栏（'+hOpen.toFixed(0)+' → '+hOff.toFixed(0)+' px）');
  A(hBack>100&&hBack>hOff+50, '展开后可读（'+hBack.toFixed(0)+' px，收起 '+hOff.toFixed(0)+' px）');
  /* 面板文字里必须出现的几项（v9.41 起换口径：永磁自持 / 4 K 运行） */
  var t=(document.getElementById('sout')||{}).textContent||'';
  var need=['磁压比','磁帆力','永磁','拾取线圈','运行温度','净侧推力','判据'];
  for(var i=0;i<need.length;i++) A(t.indexOf(need[i])>=0,'面板含「'+need[i]+'」');
  /* v9.41 反向断言：旧的「励磁线圈 + 92 K 临界温度」口径必须已从面板撤掉，
     只允许出现在「旧口径已作废」的说明句里 ⟹ 这里查的是**标题级**措辞。 */
  var gone=['安匝是硬指标','临界温度与制冷','铜线总长','电流密度 J','卡诺 COP ⟹'];
  for(var k2=0;k2<gone.length;k2++) A(t.indexOf(gone[k2])<0,'面板不再出现旧口径「'+gone[k2]+'」');
  return out;
})()
"""


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = free_port(), free_port()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_segB_%d' % cdp)
    url = 'http://127.0.0.1:%d/%s' % (port, PAGE)
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp,
                             '--window-size=1400,900', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(150):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for t in json.load(r):
                    if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                        ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
        except Exception:
            pass
        time.sleep(0.25)
    if not ws_url:
        proc.terminate(); httpd.shutdown(); print('FAIL CDP'); return 1
    import websocket
    ws = websocket.create_connection(ws_url, timeout=300)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__exc': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:800]}
        return res.get('result', {}).get('value')

    call('Runtime.enable')
    for _ in range(200):
        if ev('!!window.__egg && !!window.__egg.seg && !!document.getElementById("sres")'):
            break
        time.sleep(0.25)
    else:
        print('FAIL 页面没就绪（可能 JS 语法错，__egg.seg 未出现）'); return 1

    r = ev(JS)
    if not isinstance(r, dict) or '__exc' in r:
        print('JS 异常：', r); ws.close(); proc.terminate(); httpd.shutdown(); return 1
    if 'fatal' in r:
        print('FATAL:', r['fatal']); ws.close(); proc.terminate(); httpd.shutdown(); return 1
    ok, bad = list(r.get('ok', [])), list(r.get('bad', []))
    num, prb = r.get('num', {}), r.get('probe', {})
    R = ref()

    def eq(label, got, exp, tol=1e-9):
        if exp == 0:
            good = abs(got) < 1e-12
        else:
            good = abs(got - exp) <= max(abs(tol), abs(exp) * 1e-9)
        (ok if good else bad).append('%s = %.10g（Python 复算 %.10g）' % (label, got, exp))

    eq('默认 r_out', r['sliders']['sSRO'], 0.9, 0)
    eq('默认 B₀', r['sliders']['sSBO'], 2.0, 0)
    eq('默认 e', r['sliders']['sSEO'], 0.02, 0)
    eq('默认 m', r['sliders']['sSMO'], 0, 0)
    for i in range(3):
        eq('B[%d]' % i, num['B'][i], R['B'][i], 1e-12)
        eq('p[%d] /Pa' % i, num['p'][i], R['p'][i], 1e-6)
        eq('F[%d] /N' % i, num['F'][i], R['F'][i], 1e-6)
        eq('σ[%d] kg/m' % i, num['sig'][i], R['sig'][i], 1e-12)
    eq('内/外 磁压比', num['pRatio'], 81.0, 1e-9)
    eq('Σ 磁帆力 /N', num['Fsum'], R['Fsum'], 1e-6)
    eq('质量梯度 dσ/dr 内→中', num['grad1'], R['grad1'], 1e-12)
    eq('质量梯度 dσ/dr 中→外', num['grad2'], R['grad2'], 1e-12)
    eq('安匝 N·I', num['NI'], R['NI'], 1e-6)
    eq('螺线管电流 I', num['Icoil'], R['Icoil'], 1e-9)
    eq('线圈电阻 R', num['Rc'], R['Rc'], 1e-12)
    eq('焦耳热（当前口径 doc）', num['Pj'], R['Pj'], 1e-6)
    eq('电流密度 J A/mm²', num['J'], R['J'], 1e-12)
    eq('Tc', num['Tc'], 92.0, 0)
    eq('ΔT', num['dT'], 208.0, 0)
    eq('卡诺 COP', num['cop'], R['cop'], 1e-12)
    eq('制冷电功 /W', num['Pcool'], R['Pcool'], 1e-9)
    eq('示意 TcFake', num['TcFake'], R['TcFake'], 1e-12)

    # ⑦ 判据
    eq('m=0 ⟹ F_side', prb['m0']['Fs'], 0.0, 0)
    eq('m=2,e=0 ⟹ F_side（必须精确 0）', prb['m2e0']['Fs'], 0.0, 0)
    eq('m=1,e=0 ⟹ F₁', prb['m1e0']['Fs'], R['F1'], 1e-9)
    eq('m=7,e=0.02 ⟹ F₁·e·m/2', prb['m7']['Fs'], ref(m=7, e=0.02)['Fs'], 1e-9)
    eq('m=12,e=1 ⟹ F₁·m/2', prb['m12e1']['Fs'], ref(m=12, e=1.0)['Fs'], 1e-9)
    # ⑧ 机制 B
    eq('B 口径 doc：F₁（应 = 88.46 kN ⟹ 元宝 88.5 kN）',
       prb['Bdoc']['F1'], ref(mech='B', cur='doc')['F1'], 1e-9)
    eq('B 口径 coil：F₁', prb['Bcoil']['F1'], ref(mech='B', cur='coil')['F1'], 1e-9)

    # 关键量单独打印，便于人工核
    print('-' * 74)
    print('默认档（r_out=0.90 / B₀=2 T / e=0.02 / m=0 / 方案C / 口径doc）')
    print('  三环 r      = %.4f / %.4f / %.4f m' % tuple(R['r']))
    print('  三环 B      = %.4f / %.4f / %.4f T' % tuple(R['B']))
    print('  三环 p      = %.4g / %.4g / %.4g Pa（内/外 = %.1f×）'
          % (R['p'][0], R['p'][1], R['p'][2], R['pRatio']))
    print('  三环 F      = %.1f / %.1f / %.1f N ⟹ Σ %.1f N = %.1f kN'
          % (R['F'][0], R['F'][1], R['F'][2], R['Fsum'], R['Fsum'] / 1e3))
    print('  安匝 N·I    = %.0f A·匝 ⟹ I = %.1f A（200 匝 / 0.30 m）' % (R['NI'], R['Icoil']))
    print('  线圈 R      = %.4f Ω（铜 φ10 mm / %.0f m）⟹ 焦耳热(实算) = %.3f MW'
          % (R['Rc'], R['llen'], R['Icoil'] ** 2 * R['Rc'] / 1e6))
    print('  口径 doc 的 I=4.6e5 A ⟹ 焦耳热 = %.2e W（不可能）' % (K['IDOC'] ** 2 * R['Rc']))
    print('  示例 m=7,e=0.02 ⟹ F_side = %.0f N ⟹ a = %.0f m/s²'
          % (ref(m=7)['Fs'], ref(m=7)['a']))
    print('-' * 74)
    for m in ok:
        print('  OK   ' + m)
    for m in bad:
        print('  FAIL ' + m)
    print('=' * 74)
    print('%d OK / %d FAIL' % (len(ok), len(bad)))
    ws.close(); proc.terminate(); httpd.shutdown()
    return 0 if not bad else 1


if __name__ == '__main__':
    raise SystemExit(main())
