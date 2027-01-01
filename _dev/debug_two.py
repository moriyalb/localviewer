# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

targets = [
    r"E:\系列电影\1_动画\2010.Despicable.Me.小黄人系列\TODO.待下载.2017.Despicable.Me.3.神偷奶爸3",
    r"E:\系列电影\1_动画\0_独立动画片\2017.The.Emoji.Movie.表情奇幻冒险",
]
conn = core.get_conn()
for folder in targets:
    r = conn.execute("SELECT * FROM movies WHERE folder=?", (folder,)).fetchone()
    zh, jp, en = core.split_jp_zh_en(folder)
    if not zh and core.is_cjk(r["title_cn"]): zh = r["title_cn"]
    if not en: en = r["title_en"]
    queries = [x for x in [en, zh, jp, r["title_cn"]] if x]
    print("="*100)
    print("folder:", folder, "year=", r["year"])
    print("queries:", queries)
    merged = {}
    for q in queries:
        c = tmdb._search(q, r["year"])
        print(f"  q={q!r} -> {[(x['id'], x.get('title'), x.get('release_date')) for x in c[:5]]}")
        for m in c: merged[m["id"]] = m
    pick = tmdb._pick_best(list(merged.values()), en, zh, jp, r["year"])
    print("PICK:", (pick["id"], pick.get("title"), pick.get("release_date")) if pick else None)
conn.close()
