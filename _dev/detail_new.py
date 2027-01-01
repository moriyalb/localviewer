# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tmdb

ids = [687163, 969681, 1117898, 1228710, 1368337, 1084244, 1389765, 1765072]
for i in ids:
    d = tmdb._detail(i)
    if "_error" in d:
        print(i, "ERR", d); continue
    genres = [g["name"] for g in d.get("genres", [])]
    print(f"id={i} {d.get('release_date','')[:10]} | {d.get('title')} | {d.get('original_title')}")
    print(f"   genres={genres} runtime={d.get('runtime')} overview={(d.get('overview') or '')[:60]}")
