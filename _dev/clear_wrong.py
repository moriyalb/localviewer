# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
conn = core.get_conn()
rows = conn.execute("""SELECT m.folder, m.title_cn, mt.title, mt.tmdb_id
                       FROM movies m JOIN meta mt ON m.folder=mt.folder
                       WHERE mt.tmdb_id=1387507""").fetchall()
for r in rows:
    print("清除:", r[1], "->", r[2])
    conn.execute("DELETE FROM meta WHERE folder=?", (r[0],))
conn.commit()
print("剩余缓存:", conn.execute("SELECT COUNT(*) FROM meta WHERE matched=1").fetchone()[0])
conn.close()
