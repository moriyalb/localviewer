# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

c = core.get_conn()
print("== DB 中 Star Trek / 星际 记录 ==")
for r in c.execute("SELECT folder, title_cn FROM movies WHERE folder LIKE '%Star.Trek%' OR folder LIKE '%星际%'"):
    print(" ", r["title_cn"], "|", r["folder"])

print("\n== TMDB 核实 Renegades 2015 ==")
for m in tmdb._search("Star Trek Renegades", 2015)[:5]:
    print(f"  id={m['id']} {m.get('release_date','')[:10]} | {m.get('title')} / {m.get('original_title')} pop={m.get('popularity')}")
