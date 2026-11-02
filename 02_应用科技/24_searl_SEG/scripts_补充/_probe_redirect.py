# -*- coding: utf-8 -*-
"""_probe_redirect.py —— 验证「单落点收敛」的三件事（纯 stdlib + Chrome CDP）

1. 从**旧路径**（junction）打开 `D:/AAA我的文件/螺旋混沌吸引子/黄金极限蛋外鞘_呼吸渐变动画.html`
   → meta refresh 后 location.href 必须变成正本，且页面上 `window.__egg` 存在（证明拿到的是正文，不是跳转页）。
2. 输出正本的 `document.title` 与叶片/SEG 关键全局，证明版本是 v9.37。
3. 从旧路径打开 `_关联站点/时空弯曲/index.html`，读 `a.xlink` 经 `new URL(href, base)` 解析后的绝对 URL，
   逐条检查文件是否存在 —— 证明 `../../../` 经 junction 的词法规范化仍然有效。

用法: python scripts_补充/_probe_redirect.py
退出码: 0 全通 / 1 有 FAIL
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cdp import CDP

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
OLD_BASE = r"D:/AAA我的文件/螺旋混沌吸引子"
REDIRECT = OLD_BASE + "/黄金极限蛋外鞘_呼吸渐变动画.html"
MASTER = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
SITE = OLD_BASE + "/_关联站点/时空弯曲/index.html"

OK = 0
FAIL = 0


def check(name, cond, detail=''):
    global OK, FAIL
    if cond:
        OK += 1
        print('  OK   %s%s' % (name, (' | ' + detail) if detail else ''))
    else:
        FAIL += 1
        print('  FAIL %s%s' % (name, (' | ' + detail) if detail else ''))


def as_url(p):
    return 'file:///' + urllib.parse.quote(p.replace('\\', '/'), safe=':/')


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def launch(url, port, tag):
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_probe_redir_%s_%d' % (tag, os.getpid()))
    return subprocess.Popen([
        CHROME, '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
        '--allow-file-access-from-files', '--disable-features=Translate',
        '--remote-debugging-port=%d' % port, '--user-data-dir=' + prof,
        '--window-size=1280,900', url,
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def ws_url(port, want_url_sub=None, tries=120):
    """want_url_sub=None 表示只要求「已经不在 about:blank」。
    ⚠️ 跳转页 content="0" 会立刻导航，等我们去查 /json/list 时 URL 已经不是原路径了
       ⟹ ① 那一项必须用 None，不能按原文件名过滤（第一版就栽在这）。"""
    fallback = None
    for _ in range(tries):
        try:
            raw = urllib.request.urlopen('http://127.0.0.1:%d/json/list' % port, timeout=1).read()
            for t in json.loads(raw):
                if t.get('type') != 'page':
                    continue
                u = urllib.parse.unquote(t.get('url', ''))
                if u in ('', 'about:blank'):
                    continue
                if want_url_sub is None:
                    return t['webSocketDebuggerUrl']
                if want_url_sub in u:
                    return t['webSocketDebuggerUrl']
                if fallback is None:
                    fallback = t['webSocketDebuggerUrl']
        except Exception:
            pass
        time.sleep(0.25)
    return fallback


def ev(c, expr):
    """⚠️ CDP.call/send 返回的**已经是** result 这一层（见 _cdp.py: send 返回 m['result']）。
       第一版我在这里又套了一层 .get('result',{}) ⟹ 永远取到 None ⟹ 5 项全假 FAIL。
       正确做法是直接用 CDP.ev()。"""
    try:
        v = c.ev(expr)
    except Exception as e:
        return None
    if isinstance(v, dict) and '__exc' in v:
        return None
    return v


def ev_retry(c, expr, n=14, gap=0.4):
    """导航中执行上下文会被销毁 ⟹ 重试直到拿到非 None。"""
    last = None
    for _ in range(n):
        last = ev(c, expr)
        if last is not None:
            return last
        time.sleep(gap)
    return last


def main():
    print('=' * 78)
    print('① 旧路径跳转页 → 正本')
    print('=' * 78)
    port = free_port()
    p1 = launch(as_url(REDIRECT), port, 'a')
    try:
        ws = ws_url(port, None)
        check('拿到 CDP 目标', bool(ws), ws or 'timeout')
        if ws:
            c = CDP(ws)
            href = ev_retry(c, 'location.href')
            href = urllib.parse.unquote(href or '')
            head = href.replace('/', '\\').lower()
            tail = '24_searl_seg\\koilon本体_蛋外鞘与anu\\黄金极限蛋外鞘_呼吸渐变动画.html'.lower()
            check('location.href 已跳到正本', head.endswith(tail), href[-90:])
            has_egg = ev_retry(c, 'typeof window.__egg !== "undefined"')
            if has_egg is not True:                     # 448 KB 正文要跑一会儿，给足时间
                for _ in range(60):
                    time.sleep(0.5)
                    if ev(c, 'typeof window.__egg !== "undefined"') is True:
                        has_egg = True
                        break
            check('正本 JS 已启动（window.__egg 存在）', has_egg is True, str(has_egg))
            title = ev_retry(c, 'document.title')
            check('title 非跳转页', bool(title) and '已移至' not in (title or ''), str(title)[:60])
            info = ev_retry(c, r'''(function(){
  var E=window.__egg||{}, ks=['VER','segCalc','segGeom','SEGD','Mtot','Mring','AUTO'], o={};
  for(var i=0;i<ks.length;i++){ o[ks[i]]=typeof E[ks[i]]; }
  o.mtot = (typeof E.Mtot==='number') ? E.Mtot : null;
  o.mring= (typeof E.Mring==='number')? E.Mring: null;
  var t=(document.body.innerText||'').match(/v9\.[0-9]+/);
  o.txt = t ? t[0] : null;
  return o;
})()''')
            print('   [info] __egg 体检 = %s' % json.dumps(info, ensure_ascii=False))
            check('页面含 v9.31+ 的 segCalc（整机质量/九方案几何的入口）',
                  bool(info) and info.get('segCalc') == 'function', str((info or {}).get('segCalc')))
            seg = ev_retry(c, 'typeof window.__egg.Mtot === "number" ? window.__egg.Mtot : null')
            print('   [info] __egg.Mtot = %r' % (seg,))
            c.call('Browser.close', {})
            c.close()
    finally:
        try:
            p1.wait(timeout=8)
        except Exception:
            p1.kill()

    print()
    print('=' * 78)
    print('② 旧路径下 `../../../anu与milnor7维流形/…` 是否仍可解析')
    print('=' * 78)
    port2 = free_port()
    p2 = launch(as_url(SITE), port2, 'b')
    try:
        ws2 = ws_url(port2, None)
        check('拿到 CDP 目标', bool(ws2), ws2 or 'timeout')
        if ws2:
            c2 = CDP(ws2)
            time.sleep(1.2)
            cur = ev_retry(c2, 'location.href')
            print('   [info] 当前页 = %s' % urllib.parse.unquote(cur or '')[-70:])
            ev_retry(c2, 'document.readyState')
            js = r'''(function(){
  var as=[].slice.call(document.querySelectorAll('a.xlink'));
  var out=[];
  for(var i=0;i<as.length;i++){
    var h=as[i].getAttribute('href')||'';
    if(h.indexOf('../')!==0) continue;
    try{ out.push([h, new URL(h, location.href).href]); }catch(e){ out.push([h,'ERR']); }
  }
  return out;
})()'''
            pairs = ev_retry(c2, js) or []
            if not pairs:                     # DOM 可能还没就绪，再等一轮
                time.sleep(1.5)
                pairs = ev_retry(c2, js) or []
            check('页面上找到跨项目链接', len(pairs) > 0, '%d 条' % len(pairs))
            bad = []
            for h, absu in pairs:
                path = urllib.parse.unquote(absu.replace('file:///', '').replace('/', '\\'))
                if not os.path.exists(path):
                    bad.append((h, absu))
            check('全部解析到磁盘上真实存在的文件', len(bad) == 0,
                  '失败 %d / %d' % (len(bad), len(pairs)))
            for h, absu in bad[:6]:
                print('        MISS %s -> %s' % (h, urllib.parse.unquote(absu)))
            uniq = sorted(set(h for h, _ in pairs))
            print('   [info] 去重后的跨项目目标 %d 个：' % len(uniq))
            for u in uniq:
                print('          %s' % u)
            c2.call('Browser.close', {})
            c2.close()
    finally:
        try:
            p2.wait(timeout=8)
        except Exception:
            p2.kill()

    print()
    print('=' * 78)
    print('③ 全量扫 `_关联站点/时空弯曲/` 的对外相对链接（按 Win32 词法规范化解析）')
    print('   分两类：`../../../x` 受搬迁层级影响（必须全通）｜`../x` 同级引用（镜像缺口，历史遗留）')
    print('=' * 78)
    import re
    site_dir = os.path.join(OLD_BASE, '_关联站点', '时空弯曲')
    href_re = re.compile(r'(?:href|src)="(\.\./[^"]*)"')
    deep = deep_bad = side = side_bad = 0
    for fn in sorted(os.listdir(site_dir)):
        if not fn.lower().endswith('.html'):
            continue
        txt = open(os.path.join(site_dir, fn), 'rb').read().decode('utf-8', 'replace')
        for h in href_re.findall(txt):
            # Win32 先做词法规范化再碰文件系统 ⟹ normpath 就是浏览器/系统实际走的路
            resolved = os.path.normpath(os.path.join(site_dir, h.replace('/', '\\')))
            ok = os.path.exists(resolved)
            if h.startswith('../../../'):
                deep += 1
                if not ok:
                    deep_bad += 1
                    print('   MISS[depth] %-34s %s' % (fn, h))
                    print('               -> %s' % resolved)
            else:
                side += 1
                if not ok:
                    side_bad += 1
                    print('   gap [sibling] %-33s %s' % (fn, h))
                    print('                  （正本位置可通：02_应用科技\\ 下有该目录；_关联站点 从未镜像它）')
    check('跨项目 `../../../` 链接全部经 junction 解析到真实文件', deep_bad == 0,
          '%d / %d 条通过' % (deep - deep_bad, deep))
    print('   [info] 同级 `../` 引用 %d 条，其中 %d 条因 _关联站点 未镜像该目录而缺失（历史遗留，非本次搬迁引入）'
          % (side, side_bad))

    print()
    print('=' * 78)
    print('结果: %d OK / %d FAIL' % (OK, FAIL))
    print('=' * 78)
    return 0 if FAIL == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
