# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
conn = core.get_conn()
for r in conn.execute("SELECT folder, title_cn, title_en, year FROM movies WHERE folder LIKE '%Conan%' ORDER BY year"):
    print(f"[{r['year']}] {r['folder']}")
    print(f"      cn={r['title_cn']!r} en={r['title_en']!r}")
conn.close()
