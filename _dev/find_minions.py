# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Rise.of.Gru%' OR folder LIKE '%Despicable%' OR title_cn LIKE '%小黄人%' OR title_cn LIKE '%格鲁%'").fetchall()
for r in rows:
    print("本地:", dict(r))
    mt = conn.execute("SELECT tmdb_id,title,matched FROM meta WHERE folder=?", (r["folder"],)).fetchone()
    print("  缓存:", dict(mt) if mt else None)
    zh, jp, en = core.split_jp_zh_en(r["folder"])
    print("  拆分: zh=", repr(zh), "jp=", repr(jp), "en=", repr(en))
conn.close()

print("\n--- 复现检索 ---")
for q, y in [("Minions The Rise of Gru", 2022), ("Minions Rise of Gru", 2022), ("小黄人大眼萌", 2022)]:
    cands = tmdb._search(q, y)
    print(f"\nquery={q!r} 候选 {len(cands)}")
    for m in cands[:5]:
        print(f"  id={m['id']} {m.get('release_date','')[:10]} {m.get('original_title')} / {m.get('title')} pop={m.get('popularity')}")
