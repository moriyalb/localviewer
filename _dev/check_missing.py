# -*- coding: utf-8 -*-
import os, core
conn = core.get_conn()
db_folders = {r["folder"] for r in conn.execute("SELECT folder FROM movies WHERE source_root=?", ("E:\\电影",))}
conn.close()

ROOT = r"E:\电影"
missing = []
for dp, dns, fns in os.walk(ROOT):
    vids = [f for f in fns if os.path.splitext(f)[1].lower() in core.VIDEO_EXT]
    if vids and dp not in db_folders:
        missing.append((dp, vids))
print("DB 中 E:\\电影 条目:", len(db_folders))
print("磁盘有视频但缺失:", len(missing))
for dp, v in missing:
    print("  ", dp, "=>", v)
