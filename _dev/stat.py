# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
conn = core.get_conn()
for r in conn.execute("SELECT title_cn, folder, videos FROM movies WHERE is_tv=1"):
    print("【%s】" % r[0])
    print("  folder:", r[1])
    print("  videos:", r[2])
conn.close()
