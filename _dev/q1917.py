# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
c = core.get_conn()
for r in c.execute("SELECT source_root, folder, title_cn, title_en FROM movies WHERE folder LIKE '%1917%'"):
    print(r["source_root"], "|", r["title_cn"], "|", r["title_en"], "|", r["folder"])
