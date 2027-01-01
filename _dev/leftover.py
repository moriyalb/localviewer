# -*- coding: utf-8 -*-
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core
JUNK_EXT = {".exe", ".txt", ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".xml", ".bc!", ".lnk", ".bak", ".ico"}
for root in core.CFG["roots"]:
    if not os.path.isdir(root): continue
    for dp, dn, fn in os.walk(root):
        if os.path.basename(dp).lower() in core.SKIP_DIRS: continue
        for f in fn:
            ext = os.path.splitext(f)[1].lower()
            if ext in JUNK_EXT:
                fp = os.path.join(dp, f)
                try: sz = os.path.getsize(fp)
                except OSError: sz = -1
                print(f"{ext} {sz}B  {fp}")
