# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

conn = core.get_conn()
rows = conn.execute("SELECT id, folder, videos FROM movies").fetchall()
changed = 0
tv_now = 0
for r in rows:
    videos = json.loads(r["videos"] or "[]")
    name = os.path.basename(r["folder"])
    new_tv = 1 if core.is_tv_folder(videos, name, r["folder"]) else 0
    old = conn.execute("SELECT is_tv FROM movies WHERE id=?", (r["id"],)).fetchone()[0]
    if new_tv != old:
        conn.execute("UPDATE movies SET is_tv=? WHERE id=?", (new_tv, r["id"]))
        changed += 1
    tv_now += new_tv
conn.commit()
print(f"总 {len(rows)}，变更 {changed}，当前剧集 {tv_now}，电影 {len(rows)-tv_now}")
print("\n仍标记为剧集:")
for r in conn.execute("SELECT title_cn, folder FROM movies WHERE is_tv=1"):
    print("  tv:", r[0])
conn.close()
