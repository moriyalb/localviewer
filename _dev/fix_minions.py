# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
rows = conn.execute("SELECT * FROM movies WHERE folder LIKE '%Rise.of.Gru%' OR folder LIKE '%隻眼%'").fetchall()
for row in rows:
    zh, jp, en = core.split_jp_zh_en(row["folder"])
    print(f"[{row['year']}] {row['folder']}")
    print(f"  拆分: zh={zh!r} jp={jp!r} en={en!r}")
    conn.execute("DELETE FROM meta WHERE folder=?", (row["folder"],))
    conn.commit()
    meta = tmdb.lookup(row["folder"], row["title_cn"], row["title_en"], row["year"])
    print(f"  => id={meta['tmdb_id']} title={meta['title']} 片长={meta['runtime']} 导演={meta['director']} 类型={meta['genres']}")
conn.close()
