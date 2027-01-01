# -*- coding: utf-8 -*-
import os, sys, csv, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

CSV = r"E:\系列电影\影片整理清单_明细.csv"
rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
rename = [r for r in rows if r["处理"] == "重命名" and "剧集" not in r["备注"]]
print(f"非剧集待重命名: {len(rename)}\n")

for r in rename:
    d = r["路径"]
    name = os.path.basename(d)
    vids = []
    try:
        for f in os.listdir(d):
            if os.path.splitext(f)[1].lower() in core.VIDEO_EXT:
                vids.append(f)
    except OSError as e:
        vids = [f"ERR {e}"]
    print(f"◆ {name}")
    print(f"  路径: {d}")
    for v in vids: print(f"    🎬 {v}")
    print()
