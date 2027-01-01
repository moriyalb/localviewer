# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Superman%' OR title_cn LIKE '%超人%'").fetchall()
for r in rows:
    print("=" * 50)
    print("folder:", r["folder"])
    print("cn:", r["title_cn"], "| en:", r["title_en"], "| year:", r["year"], "| todo:", r["is_todo"])
    print("videos:", r["videos"])
    m = conn.execute("SELECT * FROM meta WHERE folder=?", (r["folder"],)).fetchone()
    if m:
        print("  TMDB id:", m["tmdb_id"], "| matched:", m["matched"], "| title:", m["title"])
        print("  date/overview:", (m["overview"] or "")[:60])
    else:
        print("  无 meta 缓存")
conn.close()
