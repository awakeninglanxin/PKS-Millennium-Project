# -*- coding: utf-8 -*-
"""蛋外鞘 v9.2：把「⇅ 上下等密」改为**默认开启**。

改动
1. 新增 SYM_DEF 开关：默认 true；探针/对照实验可用 ?symlock=0 关掉
   （SimpleHTTPRequestHandler.translate_path 会剥掉 query，静态服务直接可用）。
2. boot() 末尾首帧之后再自动 symStart()（延迟 900 ms，别挡住预热与首帧）。
3. 按钮 title 与标定完成提示同步口径（整幅线密度，不是覆盖区密度）。
4. __eggSym 暴露 def / auto 字段。

幂等：每个锚点 assert count==1；重复执行会因锚点消失而报错（不会二次写入）。
"""
import io, os, sys, hashlib

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
PAGE = os.path.join(ROOT, "黄金极限蛋外鞘_呼吸渐变动画.html")

REPS = []

# ① 开关常量：放在 SYM_LAM 之前
REPS.append((
"""var SYM_LAM=[0.20,0.45,0.70,0.95];""",
"""/* 上下等密是否**默认开启**（老师 2026-11-01 指定）：默认 true。
   探针 / 对照实验要拿「未接管的 Ω₀」时，在 URL 上加 ?symlock=0 或 ?nosym=1 关掉。 */
var SYM_DEF=!/[?&](symlock=0|nosym=1)(&|$)/.test(location.search||'');
var SYM_LAM=[0.20,0.45,0.70,0.95];"""))

# ② 按钮 title：口径改成整幅线密度
REPS.append((
"""title="按当前参数现场标定 Ω₀(λ)，让正视图里**上半与下半的覆盖区密度一样**（λ 0→1 全过程跟踪）。再点一次关闭并恢复原 Ω₀。">⇅ 上下等密</button>""",
"""title="默认开启。按当前参数现场标定 Ω₀(λ)，让正视图里**上半与下半的整幅线密度一样**（λ 0→1 全过程跟踪）。再点一次关闭并恢复原 Ω₀。">⇅ 上下等密</button>"""))

# ③ 标定完成提示：加「默认开启」与「改参数要重标定」
REPS.append((
"""  if(el) el.innerHTML='已按当前参数标定：'+s+'<br>Ω₀ 的滑杆值会随呼吸自动变（此模式下被接管）。';""",
"""  if(el) el.innerHTML='已按当前参数标定：'+s
    +'<br>Ω₀ 的滑杆值会随呼吸自动变（此模式下被接管）。'
    +'<br>改了 rc / R / J / EPS 之后请再点一次按钮重标定（这张表是按标定那一刻的参数算的）。';"""))

# ④ 暴露 def / auto
REPS.append((
"""window.__eggSym={start:symStart,stop:symStop,ratio:symRatio,
                 state:function(){return {lock:!!R.symLock,tab:R.symTab,job:!!symJob};}};""",
"""window.__eggSym={start:symStart,stop:symStop,ratio:symRatio,def:SYM_DEF,
                 state:function(){return {lock:!!R.symLock,tab:R.symTab,job:!!symJob,
                                          def:SYM_DEF,om0:R.symOm0};}};"""))

# ⑤ boot 末尾：首帧后自动开
REPS.append((
"""  setInterval(function(){fillChk();fillSamp();},600);
  requestAnimationFrame(frame);
}""",
"""  setInterval(function(){fillChk();fillSamp();},600);
  requestAnimationFrame(frame);
  /* 「上下等密」默认开启：等首帧画出来再标定，别挡住预热 / 首屏。
     标定本身分帧跑（symStep 每个 setTimeout 一个 λ 点），约 7~9 s，按钮会显示进度。 */
  if(SYM_DEF) setTimeout(function(){ if(!R.symLock&&!symJob) symStart(); },900);
}"""))


def main():
    dry = '--dry' in sys.argv
    b = open(PAGE, 'rb').read()
    t = b.decode('utf-8')
    print('before: %d B  LF=%d CRLF=%d md5=%s'
          % (len(b), b.count(b'\n'), b.count(b'\r\n'), hashlib.md5(b).hexdigest()[:10]))
    out = t
    for i, (old, new) in enumerate(REPS, 1):
        n = out.count(old)
        print('  锚点 %d：%d 处' % (i, n))
        assert n == 1, '锚点 %d 计数 = %d（应为 1）' % (i, n)
        out = out.replace(old, new)
    if dry:
        print('dry-run：%d → %d B' % (len(b), len(out.encode('utf-8'))))
        return
    d = out.encode('utf-8')
    with open(PAGE, 'r+b') as f:
        f.seek(0)
        f.write(d)
        f.flush()
        f.truncate()
    b2 = open(PAGE, 'rb').read()
    print('after : %d B  LF=%d CRLF=%d md5=%s'
          % (len(b2), b2.count(b'\n'), b2.count(b'\r\n'), hashlib.md5(b2).hexdigest()[:10]))
    s = b2.decode('utf-8')
    for k in ('SYM_DEF', 'symlock=0', 'if(SYM_DEF) setTimeout', 'def:SYM_DEF'):
        print('  %-28s %d' % (k, s.count(k)))


main()
