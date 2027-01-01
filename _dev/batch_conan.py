# -*- coding: utf-8 -*-
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Conan%' ORDER BY year").fetchall()
ok, fail = 0, 0
for r in rows:
    cached = conn.execute("SELECT matched FROM meta WHERE folder=?", (r["folder"],)).fetchone()
    if cached and cached["matched"] == 1:
        continue
    meta = tmdb.lookup(r["folder"], r["title_cn"], r["title_en"], r["year"])
    if meta["matched"] == 1:
        ok += 1
        print(f"  [{r['year']}] OK  id={meta['tmdb_id']} {meta['title']} ({meta['runtime']}分)")
    else:
        fail += 1
        print(f"  [{r['year']}] 未匹配  {r['title_cn']}")
    time.sleep(0.3)
print(f"\n新配成功 {ok}，未匹配 {fail}，共 {len(rows)}")
conn.close()
