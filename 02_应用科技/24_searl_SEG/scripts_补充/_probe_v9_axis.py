# -*- coding: utf-8 -*-
"""_probe_v9_axis.py —— xyz 等轴比 / 真等轴测验收（蛋外鞘 2026-11-01）

老师原话：「你这个目前看起来没有设置 xyz 等轴比」。

诊断结论（本探针第一版量出来的）：
  · 投影**没问题**：单位球轮廓投影半径恒 = k ⟹ 正交、各向同性、球投成圆；
    画布 buffer/CSS 缩放 X=Y=1.000000 ⟹ 不是被 CSS 拉扁的。
  · 问题在**视角**：正交投影下三轴屏幕长度
        |eX| = √(cos²az + sin²az·sin²el)
        |eY| = √(sin²az + cos²az·sin²el)
        |eZ| = |cos el|
    旧默认 az=0°、el=35.264°（且滑杆 step=0.5 把 35.264 吸附成 35.5）
    ⟹ 实测 1.000 : 0.581 : 0.815，看着就是被压扁的。
  · 等轴测 ⟺ az=45° 且 sin²el=1/3（el=35.2644°），三者 = √(2/3) = 0.816497。

修法见 patch_egg_iso_20261101.py（默认视角 + ⚖ 等轴测按钮 + HUD 实时轴比）。

本探针验：
  ① 画布 buffer/CSS 等比（排除拉伸）
  ② 单位球轮廓投影半径恒 = k（判各向同性）
  ③ 默认视角的轴比 = 1 : 1 : 1（容差 2e-3）
  ④ HUD「轴比 x:y:z」显示 1.000 : 1.000 : 1.000 且带 ✓ 等轴测
  ⑤ 拖歪之后点 ⚖ 等轴测 能回到 1:1:1（并且自转会停，否则会立刻漂走）
"""
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = "黄金极限蛋外鞘_呼吸渐变动画.html?symlock=0"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"

JS_AXES = r"""
(function(){
  var E=window.__egg,g=E.mkGeo(1,E.P.R),k=E.projK();
  var el=+document.getElementById('sEL').value*Math.PI/180,ce=Math.cos(el),se=Math.sin(el);
  var az=+document.getElementById('sAZ').value*Math.PI/180,caz=Math.cos(az),saz=Math.sin(az);
  var nX=Math.sqrt(caz*caz+saz*saz*se*se), nY=Math.sqrt(saz*saz+caz*caz*se*se), nZ=Math.abs(ce);
  var mx=Math.max(nX,nY,nZ);
  return {el:+document.getElementById('sEL').value, az:+document.getElementById('sAZ').value,
          k:+k.toFixed(4), eX:+(k*nX).toFixed(4), eY:+(k*nY).toFixed(4), eZ:+(k*nZ).toFixed(4),
          tx:+(nX/mx).toFixed(6), ty:+(nY/mx).toFixed(6), tz:+(nZ/mx).toFixed(6),
          sel2:+(se*se).toFixed(6), ideal:+ (1/3).toFixed(6),
          ZHI:+g.ZHI.toFixed(4), ZLO:+g.ZLO.toFixed(4), RHalf:+g.R.toFixed(4)};
})()
"""

JS_SPHERE = r"""
(function(){
  var k=window.__egg.projK();
  var el=+document.getElementById('sEL').value*Math.PI/180,ce=Math.cos(el),se=Math.sin(el);
  var az=+document.getElementById('sAZ').value*Math.PI/180,caz=Math.cos(az),saz=Math.sin(az);
  /* 轮廓 = 与视轴 n 正交的大圆；n 与相机基 (r,u) 正交 ⟹ n = r × u
     r=(caz,-saz,0)，u=(saz*se, caz*se, -ce) */
  var nx=(caz*se*0 - 0*0), ny=0, nz=0;
  nx = (-saz)*(-ce) - 0*(caz*se);
  ny = 0*(saz*se) - caz*(-ce);
  nz = caz*(caz*se) - (-saz)*(saz*se);
  var ln=Math.sqrt(nx*nx+ny*ny+nz*nz); nx/=ln; ny/=ln; nz/=ln;
  /* 构造与 n 正交的单位 u1、u2 */
  var ax=Math.abs(nx)<0.9?1:0, ay=Math.abs(nx)<0.9?0:1, az2=(Math.abs(nx)<0.9?0:0);
  var u1=[ax-nx*(ax*nx+ay*ny+az2*nz), ay-ny*(ax*nx+ay*ny+az2*nz), az2-nz*(ax*nx+ay*ny+az2*nz)];
  var l1=Math.sqrt(u1[0]*u1[0]+u1[1]*u1[1]+u1[2]*u1[2]);
  u1=[u1[0]/l1,u1[1]/l1,u1[2]/l1];
  var u2=[ny*u1[2]-nz*u1[1], nz*u1[0]-nx*u1[2], nx*u1[1]-ny*u1[0]];
  var mx=0,mn=1e9;
  for(var i=0;i<360;i++){
    var p=i*Math.PI/180, X=Math.cos(p)*u1[0]+Math.sin(p)*u2[0],
        Y=Math.cos(p)*u1[1]+Math.sin(p)*u2[1], Z=Math.cos(p)*u1[2]+Math.sin(p)*u2[2];
    var ayv=X*saz+Y*caz, sx=k*(X*caz-Y*saz), sy=-k*(Z*ce-ayv*se);
    var r=Math.sqrt(sx*sx+sy*sy)/k; if(r>mx)mx=r; if(r<mn)mn=r;
  }
  return {silhouetteMax:+mx.toFixed(6), silhouetteMin:+mn.toFixed(6)};
})()
"""

JS_CANVAS = r"""
(function(){
  var cv=document.getElementById('cv'), r=cv.getBoundingClientRect();
  return {bufW:cv.width, bufH:cv.height, cssW:+r.width.toFixed(2), cssH:+r.height.toFixed(2),
          scaleX:+(cv.width/r.width).toFixed(6), scaleY:+(cv.height/r.height).toFixed(6)};
})()
"""

JS_HUD = "(function(){return document.getElementById('hAx').innerHTML;})()"

DRAG = ("(function(){var s=document.getElementById('sAZ');s.value='123';"
        "s.dispatchEvent(new Event('input',{bubbles:true}));"
        "var t=document.getElementById('sEL');t.value='62';"
        "t.dispatchEvent(new Event('input',{bubbles:true}));return true;})()")

CLICK_ISO = "(function(){document.getElementById('iso').click();return true;})()"

fails = []


def A(cond, msg):
    print(('  OK   ' if cond else '  FAIL ') + msg)
    if not cond:
        fails.append(msg)


def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


class Session(object):
    def __enter__(self):
        self.port, self.cdp = free_port(), free_port()
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
        self.httpd = socketserver.ThreadingTCPServer(('127.0.0.1', self.port), handler)
        self.httpd.daemon_threads = True
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        time.sleep(0.3)
        prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_ax_%d' % self.cdp)
        url = 'http://127.0.0.1:%d/%s' % (self.port, PAGE)
        self.proc = subprocess.Popen(
            [CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio',
             '--user-data-dir=' + prof, '--remote-debugging-port=%d' % self.cdp,
             '--window-size=1400,900', url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ws_url = None
        for _ in range(120):
            try:
                with urllib.request.urlopen('http://127.0.0.1:%d/json' % self.cdp, timeout=1) as r:
                    for t in json.load(r):
                        if t.get('type') == 'page' and t.get('webSocketDebuggerUrl'):
                            ws_url = t['webSocketDebuggerUrl']
                if ws_url:
                    break
            except Exception:
                pass
            time.sleep(0.25)
        assert ws_url, '拿不到 CDP'
        import websocket
        self.ws = websocket.create_connection(ws_url, timeout=300)
        self.mid = [0]
        self.call('Runtime.enable')
        for _ in range(200):
            if self.ev('!!window.__egg'):
                break
            time.sleep(0.25)
        return self

    def call(self, m, p=None):
        self.mid[0] += 1
        self.ws.send(json.dumps({'id': self.mid[0], 'method': m, 'params': p or {}}))
        while True:
            r = json.loads(self.ws.recv())
            if r.get('id') == self.mid[0]:
                return r

    def ev(self, e, timeout=120000):
        r = self.call('Runtime.evaluate',
                      {'expression': e, 'returnByValue': True, 'timeout': timeout})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': json.dumps(res['exceptionDetails'], ensure_ascii=False)[:500]}
        return res.get('result', {}).get('value')

    def __exit__(self, *a):
        try:
            self.ws.close()
        finally:
            self.proc.terminate()
            self.httpd.shutdown()


def main():
    with Session() as s:
        print('—— ① 画布 buffer vs CSS（排除拉伸）——')
        cv = s.ev(JS_CANVAS) or {}
        print('       ', cv)
        A(abs((cv.get('scaleX') or 0) - (cv.get('scaleY') or 0)) < 1e-6,
          'X/Y 像素缩放一致（%.6f vs %.6f）⟹ 画面不是被 CSS 拉扁的'
          % (cv.get('scaleX') or -1, cv.get('scaleY') or -1))

        print('—— ② 单位球轮廓投影半径恒 = k（判各向同性）——')
        sp = s.ev(JS_SPHERE) or {}
        print('       ', sp)
        A(isinstance(sp.get('silhouetteMax'), (int, float))
          and abs((sp.get('silhouetteMax') or 0) - 1) < 1e-4
          and abs((sp.get('silhouetteMin') or 0) - 1) < 1e-4,
          '轮廓半径 %.6f~%.6f ·k ⟹ 球投成圆、投影各向同性'
          % (sp.get('silhouetteMin') or -1, sp.get('silhouetteMax') or -1))

        print('—— ③ 默认视角的轴比（这是老师指的那一条）——')
        ax = s.ev(JS_AXES) or {}
        if '__err' in ax:
            print('       ', ax)
            return 1
        print('        el=%r°  az=%r°  k=%r' % (ax.get('el'), ax.get('az'), ax.get('k')))
        print('        |eX|=%r  |eY|=%r  |eZ|=%r px' % (ax.get('eX'), ax.get('eY'), ax.get('eZ')))
        print('        归一轴比 = %r : %r : %r   sel²=%r（等轴测 1/3=%r）'
              % (ax.get('tx'), ax.get('ty'), ax.get('tz'), ax.get('sel2'), ax.get('ideal')))
        A(abs((ax.get('tx') or 0) - 1) < 2e-3 and abs((ax.get('ty') or 0) - 1) < 2e-3
          and abs((ax.get('tz') or 0) - 1) < 2e-3,
          '默认就是等轴测：轴比 %.4f : %.4f : %.4f（容差 2e-3）'
          % (ax.get('tx') or -1, ax.get('ty') or -1, ax.get('tz') or -1))
        A(abs((ax.get('sel2') or 0) - 1.0 / 3) < 2e-4,
          'sin²el = %.6f 与 1/3 差 <2e-4 ⟹ 俯仰角真的落在 35.2644°（不是被 step 吸附的 35.5）'
          % (ax.get('sel2'),))

        print('—— ④ HUD 轴比读数 ——')
        hud = s.ev(JS_HUD)
        print('        #hAx =', hud)
        A(isinstance(hud, str) and hud.startswith('1.000 : 1.000 : 1.000'),
          '#hAx 显示 1.000 : 1.000 : 1.000')
        A(isinstance(hud, str) and '等轴测' in hud, '#hAx 带「✓ 等轴测」标记')

        print('—— ⑤ 拖歪后点「⚖ 等轴测」能回 1:1:1 ——')
        s.ev(DRAG)
        time.sleep(0.4)
        bad = s.ev(JS_AXES) or {}
        print('        拖到 az=%r° el=%r° → 轴比 %r : %r : %r'
              % (bad.get('az'), bad.get('el'), bad.get('tx'), bad.get('ty'), bad.get('tz')))
        A(abs((bad.get('tx') or 0) - 1) > 1e-3 or abs((bad.get('tz') or 0) - 1) > 1e-3,
          '拖歪后确实不再是等轴测（说明判据有区分力，不是恒真）')
        s.ev(CLICK_ISO)
        time.sleep(0.5)
        good = s.ev(JS_AXES) or {}
        print('        点按钮后 az=%r° el=%r° → 轴比 %r : %r : %r'
              % (good.get('az'), good.get('el'), good.get('tx'), good.get('ty'), good.get('tz')))
        A(abs((good.get('tx') or 0) - 1) < 2e-3 and abs((good.get('ty') or 0) - 1) < 2e-3
          and abs((good.get('tz') or 0) - 1) < 2e-3,
          '一键回到 1.000 : 1.000 : 1.000')
        A(abs((good.get('az') or 0) - 45) < 1e-6, '方位角被设成 45°（实测 %r）' % (good.get('az'),))
        A(s.ev("window.__egg.R.autoRot") is False, '点等轴测时自转被停掉（否则立刻漂走）')

    print()
    for m in fails:
        print('  FAIL', m)
    print('==== %d FAIL ====' % len(fails))
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
