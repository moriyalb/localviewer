# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
c = core.get_conn()
keys = ["Hail.Mary", "Brand.New.Day", "Cat.In.The.Hat", "Mandalorian", "Odyssey", "Knightfall", "You.Can.See.Everything", "Toy.Story.5"]
for r in c.execute("SELECT id, folder, title_cn, source_root FROM movies"):
    if any(k in (r["folder"] or "") for k in keys):
        print(r["id"], "|", r["title_cn"], "|", r["folder"])
