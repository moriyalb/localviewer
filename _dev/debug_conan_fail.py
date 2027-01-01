# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%絶海%' OR folder LIKE '%業火%'").fetchall()
for r in rows:
    conn.execute("DELETE FROM meta WHERE folder=?", (r["folder"],))
conn.commit()
for r in rows:
    meta = tmdb.lookup(r["folder"], r["title_cn"], r["title_en"], r["year"])
    print(r["year"], r["title_cn"], "=> matched=", meta["matched"], "id=", meta["tmdb_id"], meta["title"])
conn.close()
