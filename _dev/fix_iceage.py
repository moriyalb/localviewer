# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

folder = r"E:\系列电影\1_动画\2002.Ice.Age.冰河世纪系列\TODO.待下载.2016.Ice.Age.Collision.Course.冰河世纪5"
conn = core.get_conn()
r = conn.execute("SELECT * FROM movies WHERE folder=?", (folder,)).fetchone()
conn.execute("DELETE FROM meta WHERE folder=?", (folder,)); conn.commit()
meta = tmdb.lookup(folder, r["title_cn"], r["title_en"], r["year"])
print(f"[{r['year']}] {r['title_cn']} => matched={meta['matched']} id={meta['tmdb_id']} {meta['title']} ({meta['runtime']}分)")
conn.close()
