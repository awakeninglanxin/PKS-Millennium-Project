# -*- coding: utf-8 -*-
"""用真机搜索结果同步 e2e_hub.js 中所有「搜「K」→ N 张」断言的计数，避免新增卡关键词破坏旧断言"""
import os, re, json, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HUB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
                   os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))),
                   'harmonograph', '_总览页_dev')
URL = 'http://127.0.0.1:8793/%EF%BC%88%E6%80%BB%E5%85%A5%E5%8F%A3%EF%BC%89%E5%85%A8%E9%83%A8%E7%BD%91%E9%A1%B5%E6%80%BB%E8%A7%88.html'
JS = r'''(async function(){
  const c = await require('D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/瑟尔讲解所需nb/_shared/cdp.js')('9361');
  await c.navigate('__URL__');
  const out = {};
  const kws = __KWS__;
  for (const kw of kws) {
    await c.ev('(function(){var q=document.getElementById("q");q.value=' + JSON.stringify(kw) +
      ';q.dispatchEvent(new Event("input",{bubbles:true}));})()');
    await new Promise(r => setTimeout(r, 260));
    out[kw] = await c.ev('document.querySelectorAll(".card:not(.hide)").length');
  }
  await c.ev('(function(){var q=document.getElementById("q");q.value="";q.dispatchEvent(new Event("input",{bubbles:true}));})()');
  c.close();
  console.log('COUNTS ' + JSON.stringify(out));
})()'''

if __name__ == '__main__':
    p = os.path.join(HUB, 'e2e_hub.js')
    s = open(p, encoding='utf-8').read()
    # 匹配 ok('搜「K」→ N 张 ...', await search('K') === N, ...)
    pat = re.compile(r"ok\('搜「([^」]+)」→ (\d+) 张[^']*',\s*await search\('[^']+'\) === (\d+)")
    kws = sorted(set(m.group(1) for m in pat.finditer(s)))
    if kws:
        import subprocess
        code = JS.replace('__URL__', URL).replace('__KWS__', json.dumps(kws, ensure_ascii=False))
        r = subprocess.run(['node', '-e', code], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode:
            print(r.stderr); sys.exit(1)
        counts = json.loads([l for l in r.stdout.splitlines() if l.startswith('COUNTS ')][0][7:])
        def repl(m):
            kw = m.group(1); n = counts[kw]
            return m.group(0).replace('→ %s 张' % m.group(2), '→ %d 张' % n).replace('=== %s' % m.group(3), '=== %d' % n)
        s2 = pat.sub(repl, s)
        if s2 != s:
            open(p, 'w', encoding='utf-8').write(s2)
            print('SYNCED', {k: counts[k] for k in kws})
        else:
            print('E2E counts already in sync')
