# -*- coding: utf-8 -*-
"""探活：models.json 里哪些模型通道现在真的能用（不花题目额度）"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hallu31 as H

p = os.path.join(os.path.expanduser("~"), ".workbuddy", "models.json")
ids = [m.get("id") for m in json.load(open(p, encoding="utf-8"))]
MSG = [{"role": "user", "content": "只回一个字：好"}]

for mid in ids:
    t0 = time.time()
    try:
        cfg = H.load_provider(mid)
    except SystemExit as e:
        print("%-30s CONFIG-ERR %s" % (mid, e)); continue
    try:
        txt, usage = H.call_model(cfg, MSG, temperature=0, max_tokens=16,
                                  timeout=40, retries=1)
        print("%-30s OK  %4ds  %-12s %r" % (mid, time.time()-t0,
              str(usage.get("total_tokens", "?")), (txt or "")[:24]))
    except Exception as e:
        msg = str(e).replace("\n", " ")[:110]
        print("%-30s FAIL %4ds  %s" % (mid, time.time()-t0, msg))
