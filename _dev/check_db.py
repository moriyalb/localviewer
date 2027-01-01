# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
c = core.get_conn()
kw = ["蜘蛛侠", "奥德赛", "Hail", "Mandalorian", "Cat", "Knightfall", "Everything", "Toy Story 5"]
for r in c.execute("SELECT id, folder, title_cn, source_root FROM movies"):
    blob = (r["folder"] or "") + " " + (r["title_cn"] or "")
    if any(k in blob for k in kw):
        print(r["id"], "|", r["title_cn"], "|", r["source_root"], "|", r["folder"])
