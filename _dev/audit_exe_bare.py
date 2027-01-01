# -*- coding: utf-8 -*-
import os, re, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

ROOTS = [r"E:\电影", r"E:\系列电影", r"E:\漫画宇宙电影", r"Y:\电影"]
SUB_EXT = {".srt", ".ass", ".ssa", ".sub", ".idx", ".vtt", ".sup", ".pgs"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".ico"}
OTHER_EXT = {".txt", ".nfo", ".url", ".torrent", ".dat", ".exe", ".html", ".ini", ".xml", ".log", ".md", ".zip", ".rar", ".7z"}
YEAR_DIR = re.compile(r"^(19|20)\d{2}$")
EP_RE = re.compile(r"S\d{1,2}E\d{1,2}", re.I)
containers = set(core.GROUP_CONTAINERS)

def walk(d, cb):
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
    cb(d, files)
    for s in dirs: walk(os.path.join(d, s), cb)

exe_by_dir = collections.defaultdict(list)
bare = []
def cb(d, files):
    name = os.path.basename(d)
    in_container = name in containers or YEAR_DIR.match(name) or ("系列" in name)
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        fp = os.path.join(d, f)
        if ext in core.VIDEO_EXT:
            if in_container and not EP_RE.search(f):
                bare.append((fp, os.path.getsize(fp)))
        elif ext == ".exe":
            exe_by_dir[d].append(f)

for r in ROOTS:
    if os.path.isdir(r): walk(r, cb)

print("=== 裸视频 ===")
for fp, sz in bare: print(f"  {sz/1024/1024:.1f}MB {fp}")

print(f"\n=== exe 共 {sum(len(v) for v in exe_by_dir.values())} 个, 分布在 {len(exe_by_dir)} 个目录 ===")
for d, fs in sorted(exe_by_dir.items(), key=lambda x:-len(x[1])):
    print(f"  [{len(fs)}] {d}")
    for f in fs[:6]: print("       -", f)
