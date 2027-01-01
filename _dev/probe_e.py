# -*- coding: utf-8 -*-
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
VIDEO = set(cfg["video_ext"])
roots = [r"E:\系列电影", r"E:\漫画宇宙电影"]

for root in roots:
    print("=" * 60); print(root)
    for dp, dns, fns in os.walk(root):
        depth = dp[len(root):].count(os.sep)
        if depth > 2:
            dns[:] = []; continue
        vids = [f for f in fns if os.path.splitext(f)[1].lower() in VIDEO]
        rel = dp.replace(root, ".")
        if dns:
            print(f"  [D] {rel}  子项: {dns[:8]}")
        if vids:
            print(f"      [视频] {vids[:2]}")
