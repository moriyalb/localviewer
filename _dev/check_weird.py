# -*- coding: utf-8 -*-
import core
conn = core.get_conn()
rows = conn.execute("SELECT year,title_cn,title_en,videos,folder FROM movies WHERE folder LIKE '%2025' AND source_root LIKE '%电影%'").fetchall()
for r in rows:
    print(r["year"], "|", r["title_cn"], "|", r["title_en"], "|", r["videos"])
    print("   ", r["folder"])
conn.close()
