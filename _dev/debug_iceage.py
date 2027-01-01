# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

folder = r"E:\系列电影\1_动画\2002.Ice.Age.冰河世纪系列\TODO.待下载.2016.Ice.Age.Collision.Course.冰河世纪5"
conn = core.get_conn()
r = conn.execute("SELECT * FROM movies WHERE folder=?", (folder,)).fetchone()
zh, jp, en = core.split_jp_zh_en(folder)
queries = [x for x in [en, zh, jp, r["title_cn"]] if x]
merged = {}
for q in queries:
    c = tmdb._search(q, r["year"])
    print(f"q={q!r} -> {[(x['id'], x.get('title'), x.get('release_date')) for x in c[:5]]}")
    for m in c: merged[m["id"]] = m
pick = tmdb._pick_best(list(merged.values()), en, zh, jp, r["year"])
print("PICK:", (pick["id"], pick.get("title"), pick.get("release_date")) if pick else None)
conn.close()
