# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
r = conn.execute("SELECT * FROM movies WHERE id=6597").fetchone()
conn.close()
zh, jp, en = core.split_jp_zh_en(r["folder"])
print("zh=", repr(zh), "jp=", repr(jp), "en=", repr(en), "year=", r["year"])
print("title_cn=", repr(r["title_cn"]), "title_en=", repr(r["title_en"]))

queries = [x for x in [en, zh, jp, r["title_cn"]] if x]
merged = {}
for q in queries:
    c = tmdb._search(q, r["year"])
    print(f"  q={q!r} -> {[(x['id'], x.get('title')) for x in c[:3]]}")
    for m in c:
        merged[m["id"]] = m

q_en = tmdb._en_tokens(en)
print("q_en tokens=", q_en)
for m in merged.values():
    e, z, j = tmdb._hits(m, q_en, zh.split(), jp.split())
    print(f"  id={m['id']} en={e} zh={z} jp={j} pop={m.get('popularity')} | {m.get('original_title')} / {m.get('title')}")
pick = tmdb._pick_best(list(merged.values()), en, zh, jp, r["year"])
print("PICK=", pick["id"] if pick else None)
