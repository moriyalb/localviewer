# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
row = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Rise.of.Gru%'").fetchone()
print("DB row: cn=", repr(row["title_cn"]), "en=", repr(row["title_en"]), "year=", row["year"])
zh, jp, en = core.split_jp_zh_en(row["folder"])
print("split: zh=", repr(zh), "jp=", repr(jp), "en=", repr(en))
if not zh: zh = row["title_cn"]
if not en: en = row["title_en"]
queries = [x for x in [en, zh, jp, row["title_cn"]] if x]
print("queries=", queries)
merged = {}
for q in queries:
    cands = tmdb._search(q, row["year"])
    print(f"  q={q!r} -> {[c['id'] for c in cands]}")
    for m in cands:
        merged[m["id"]] = m
print("merged=", list(merged.keys()))
pick = tmdb._pick_best(list(merged.values()), en, zh, jp, row["year"])
print("PICK=", pick["id"] if pick else None)
conn.close()
