# -*- coding: utf-8 -*-
import os, time, core

ROOT = r"Y:\电影"
VIDEO = set(core.VIDEO_EXT)

def walk_fast(path, depth=0):
    t0 = time.time()
    try:
        with os.scandir(path) as it:
            entries = list(it)
    except Exception as e:
        print("  无法访问:", path, e); return 0, 0
    dirs = [e for e in entries if e.is_dir(follow_symlinks=False)]
    vids = [e.name for e in entries if e.is_file(follow_symlinks=False) and os.path.splitext(e.name)[1].lower() in VIDEO]
    nd, nv = len(dirs), len(vids)
    for d in dirs:
        if d.name.lower() in core.SKIP_DIRS: continue
        a, b = walk_fast(d.path, depth+1)
        nd += a; nv += b
    dt = time.time()-t0
    if dt > 1.0:
        print(f"  慢({dt:.1f}s): {path}")
    return nd, nv

for name in sorted(os.listdir(ROOT)):
    p = os.path.join(ROOT, name)
    if not os.path.isdir(p): continue
    t = time.time()
    nd, nv = walk_fast(p)
    print(f"{name}: 目录{nd} 视频{nv} 耗时{time.time()-t:.1f}s")
