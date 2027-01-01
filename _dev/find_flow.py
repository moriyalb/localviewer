# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Flow%' OR title_cn LIKE '%猫猫%' OR title_cn LIKE '%奇幻漂流%'").fetchall()
for r in rows:
    print("本地:", dict(r))
    mt = conn.execute("SELECT * FROM meta WHERE folder=?", (r["folder"],)).fetchone()
    print("缓存 meta:", dict(mt) if mt else None)
conn.close()

print("\n--- 复现检索 ---")
for q in ["Flow", "猫猫的奇幻漂流", "漂流"]:
    cands = tmdb._search(q, 2024)
    print(f"\nquery={q}  候选 {len(cands)}")
    for m in cands[:6]:
        rd = m.get("release_date") or ""
        print(f"  id={m['id']}  {rd[:10]}  {m.get('original_title')} / {m.get('title')}  pop={m.get('popularity')}")
