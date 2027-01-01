# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Kung.Fu.Panda%' OR folder LIKE '%Kung Fu Panda%' OR title_cn LIKE '%功夫熊猫%'").fetchall()
for r in rows:
    print("本地:", dict(r))
    mt = conn.execute("SELECT tmdb_id,title,matched,updated_at FROM meta WHERE folder=?", (r["folder"],)).fetchone()
    print("  缓存:", dict(mt) if mt else None)
    zh, jp, en = core.split_jp_zh_en(r["folder"])
    print("  拆分: zh=", repr(zh), "jp=", repr(jp), "en=", repr(en))
conn.close()

print("\n--- 复现检索 ---")
for q, y in [("Kung Fu Panda 4", 2024), ("Kung Fu Panda", 2024), ("功夫熊猫4", 2024)]:
    cands = tmdb._search(q, y)
    print(f"\nquery={q!r} 候选 {len(cands)}")
    for m in cands[:5]:
        print(f"  id={m['id']} {m.get('release_date','')[:10]} {m.get('original_title')} / {m.get('title')} pop={m.get('popularity')}")
