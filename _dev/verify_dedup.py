# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
from dedup_delete import PLAN, scan_dir

gone, keep_ok, keep_bad = [], [], []
for title, dele, keep, note in PLAN:
    if os.path.isdir(dele):
        gone.append((title, dele))
    vids, _, _, _ = scan_dir(keep)
    if os.path.isdir(keep) and vids:
        keep_ok.append(title)
    else:
        keep_bad.append((title, keep, len(vids)))

print(f"待删仍残留: {len(gone)}")
for t, p in gone: print("  残留:", t, p)
print(f"保留侧完好: {len(keep_ok)}")
print(f"保留侧异常: {len(keep_bad)}")
for t, p, n in keep_bad: print("  异常:", t, p, f"视频{n}个")
