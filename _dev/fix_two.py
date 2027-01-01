# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
targets = [
    r"E:\系列电影\1_动画\2010.Despicable.Me.小黄人系列\TODO.待下载.2017.Despicable.Me.3.神偷奶爸3",
    r"E:\系列电影\1_动画\0_独立动画片\2017.The.Emoji.Movie.表情奇幻冒险",
]
for folder in targets:
    r = conn.execute("SELECT * FROM movies WHERE folder=?", (folder,)).fetchone()
    conn.execute("DELETE FROM meta WHERE folder=?", (folder,))
    conn.commit()
    meta = tmdb.lookup(folder, r["title_cn"], r["title_en"], r["year"])
    print(f"[{r['year']}] {r['title_cn']} => matched={meta['matched']} id={meta['tmdb_id']} {meta['title']} ({meta['runtime']}分)")
conn.close()
