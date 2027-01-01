# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
conn = core.get_conn()
rows = conn.execute("""SELECT m.title_cn, m.title_en, m.year, mt.title AS mt_title,
                       mt.tmdb_id, mt.matched, mt.folder
                       FROM movies m LEFT JOIN meta mt ON m.folder=mt.folder
                       WHERE mt.matched=1""").fetchall()
print("已匹配缓存:", len(rows))
for r in rows:
    print(f"  本地[{r['year']}] {r['title_cn']} / {r['title_en']}  =>  TMDB {r['mt_title']} (id {r['tmdb_id']})")
conn.close()
