# -*- coding: utf-8 -*-
import os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

ROOTS = [r"E:\电影", r"E:\系列电影", r"E:\漫画宇宙电影", r"Y:\电影"]
SUB_EXT = {".srt", ".ass", ".ssa", ".sub", ".idx", ".vtt", ".sup", ".pgs"}
SAMPLE_RE = re.compile(r"\b(sample|trailer|teaser|clip|preview|demo)\b", re.I)
EP_RE = re.compile(r"S\d{1,2}E\d{1,2}", re.I)
TV = {"Marvel's Universe TV"}

small, others = [], collections.defaultdict(list)
def walk(d):
    try: entries = os.listdir(d)
    except (OSError, PermissionError): return
    files, dirs = [], []
    for e in entries:
        full = os.path.join(d, e)
        try:
            if os.path.isdir(full):
                if e.lower() not in core.SKIP_DIRS: dirs.append(e)
            else: files.append(e)
        except OSError: continue
    name = os.path.basename(d)
    is_tv = name in TV or EP_RE.search(d)
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        fp = os.path.join(d, f)
        try: sz = os.path.getsize(fp)
        except OSError: sz = 0
        if ext in core.VIDEO_EXT and not is_tv:
            if SAMPLE_RE.search(f) or sz < 120*1024*1024:
                small.append((fp, sz, bool(SAMPLE_RE.search(f))))
        elif ext not in SUB_EXT:
            others[ext].append((fp, sz))
    for s in dirs: walk(os.path.join(d, s))

for r in ROOTS:
    if os.path.isdir(r): walk(r)

print("=== 小样/小视频(非TV, <120MB 或 小样名) ===")
for fp, sz, h in sorted(small, key=lambda x:x[1]):
    print(f"  {sz/1024/1024:7.1f}MB {'[名]' if h else '   '} {fp}")

print("\n=== 非视频非字幕 其他文件(按扩展名) ===")
for ext, lst in sorted(others.items(), key=lambda x:-len(x[1])):
    tot = sum(s for _,s in lst)
    print(f"\n{ext}  {len(lst)}个  {tot/1024/1024:.1f}MB")
    for fp, sz in lst[:8]:
        print(f"   {sz/1024/1024:7.1f}MB {fp}")
    if len(lst) > 8: print(f"   ... 另 {len(lst)-8} 个")
