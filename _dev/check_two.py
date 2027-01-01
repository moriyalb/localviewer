# -*- coding: utf-8 -*-
import os, sys, sqlite3
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
keys = ["Despicable.Me.3", "Emoji.Movie", "神偷奶爸3", "表情奇幻冒险"]
rows = []
for k in keys:
    rows += conn.execute("SELECT * FROM movies WHERE folder LIKE ?", (f"%{k}%",)).fetchall()
for r in rows:
    zh, jp, en = core.split_jp_zh_en(r["folder"])
    print("="*100)
    print("folder:", r["folder"])
    print(f"year={r['year']} is_todo={r['is_todo']} is_tv={r['is_tv']} title_cn={r['title_cn']!r} title_en={r['title_en']!r}")
    print(f"split -> zh={zh!r} jp={jp!r} en={en!r}")
    mt = conn.execute("SELECT * FROM meta WHERE folder=?", (r["folder"],)).fetchone()
    print("meta:", dict(mt) if mt else None)
conn.close()
