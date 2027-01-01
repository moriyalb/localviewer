# -*- coding: utf-8 -*-
import core
c = core.get_conn()
print("movies:", c.execute("SELECT COUNT(*) c FROM movies").fetchone()["c"])
print("Y盘:", c.execute("SELECT COUNT(*) c FROM movies WHERE source_root LIKE 'Y:%'").fetchone()["c"])
for r in c.execute("SELECT source_root, COUNT(*) c FROM movies GROUP BY source_root"):
    print("  ", r["source_root"], r["c"])
c.close()
