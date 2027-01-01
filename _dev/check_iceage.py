# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Collision.Course%' OR title_cn LIKE '%冰河世纪5%'").fetchall()
for r in rows:
    zh, jp, en = core.split_jp_zh_en(r["folder"])
    print("="*100)
    print("folder:", r["folder"])
    print(f"year={r['year']} is_todo={r['is_todo']} title_cn={r['title_cn']!r} title_en={r['title_en']!r}")
    print(f"split -> zh={zh!r} jp={jp!r} en={en!r}")
    mt = conn.execute("SELECT * FROM meta WHERE folder=?", (r["folder"],)).fetchone()
    print("meta:", dict(mt) if mt else None)
conn.close()
