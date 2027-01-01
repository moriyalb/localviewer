# -*- coding: utf-8 -*-
import json, os, re, collections

BASE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
VIDEO = set(cfg["video_ext"])

for root in cfg["roots"]:
    print("=" * 60)
    print(root, "| 存在:", os.path.isdir(root))
    if not os.path.isdir(root):
        continue
    top = sorted(os.listdir(root))
    print(f"  一级 {len(top)} 项:")
    for n in top:
        p = os.path.join(root, n)
        tag = "D" if os.path.isdir(p) else "F"
        print(f"    [{tag}] {n}")

# 统计视频数 + 抽样影片目录名
print("=" * 60)
video_total = 0
samples = []
for root in cfg["roots"]:
    if not os.path.isdir(root): continue
    for dp, dns, fns in os.walk(root):
        depth = dp[len(root):].count(os.sep)
        if depth > 3: continue
        vids = [f for f in fns if os.path.splitext(f)[1].lower() in VIDEO]
        video_total += len(vids)
        if vids and len(samples) < 25:
            samples.append((dp.replace(root, "."), vids[0]))
print("视频总数(浅层):", video_total)
print("--- 样例 目录 -> 视频 ---")
for d, v in samples:
    print("  ", d, "=>", v)
