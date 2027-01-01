# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
row = conn.execute("SELECT * FROM movies WHERE folder LIKE '%2025.Superman%'").fetchone()
print("本地:", row["title_cn"], "|", row["title_en"], "|", row["year"], "|", row["folder"])
conn.execute("DELETE FROM meta WHERE folder=?", (row["folder"],))
conn.commit(); conn.close()

meta = tmdb.lookup(row["folder"], row["title_cn"], row["title_en"], row["year"])
print("重新匹配 => id:", meta["tmdb_id"], "| matched:", meta["matched"], "| title:", meta["title"])
print("rating:", meta["rating"], "| genres:", meta["genres"], "| director:", meta["director"])
print("overview:", (meta["overview"] or "")[:80])
