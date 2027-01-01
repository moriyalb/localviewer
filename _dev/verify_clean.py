# -*- coding: utf-8 -*-
import os, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CSV = r"E:\系列电影\影片整理清单_明细.csv"
rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
dele = [r for r in rows if r["处理"] == "delete"]
print("== 不存在的 10 个 ==")
for r in dele:
    if not os.path.isfile(r["路径"]):
        print(" ", r["类别"], r["路径"])

# 重新扫描四个 root，统计残留垃圾扩展名（应为 keep 类: torrent/nfo/vob/bup/ifo/rm/md）
import core
JUNK_EXT = {".exe", ".txt", ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".xml", ".bc!", ".lnk", ".bak", ".ico"}
left = collections.Counter()
for root in core.CFG["roots"]:
    if not os.path.isdir(root): continue
    for dp, dn, fn in os.walk(root):
        if os.path.basename(dp).lower() in core.SKIP_DIRS: continue
        for f in fn:
            ext = os.path.splitext(f)[1].lower()
            if ext in JUNK_EXT: left[ext] += 1
print("\n== 重扫后残留垃圾扩展名 ==", dict(left))
