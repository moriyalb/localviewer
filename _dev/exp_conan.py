# -*- coding: utf-8 -*-
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

KANA = re.compile(r"[぀-ヿ]")
HAN = re.compile(r"[一-鿿]")
LAT = re.compile(r"[A-Za-z]")

def split_segments(folder):
    base = os.path.basename(folder)
    base = re.sub(r"^TODO\.待下载\.|^TODO\.|^TODO\b", "", base, flags=re.I).strip(" .")
    base = re.sub(r"^(?:[A-Za-z]+\d*(?:-\d+)?(?:\.x)?\.)+", "", base)
    segs = [p for p in re.split(r"[.\s]+", base) if p]
    zh, jp, en = [], [], []
    for s in segs:
        if YEAR_RE_YEAR.fullmatch(s):
            continue
        if KANA.search(s):
            jp.append(s)
        elif HAN.search(s):
            zh.append(s)
        elif LAT.search(s):
            en.append(s)
    return " ".join(zh), " ".join(jp), " ".join(en)

YEAR_RE_YEAR = re.compile(r"(19|20)\d{2}")

conn = core.get_conn()
rows = conn.execute("SELECT folder, title_cn, title_en, year FROM movies WHERE folder LIKE '%Conan%' ORDER BY year").fetchall()
for r in rows[:8]:
    zh, jp, en = split_segments(r["folder"])
    print(f"[{r['year']}] zh={zh!r} jp={jp!r} en={en!r}")
    for q in [zh, jp, en]:
        if not q: continue
        cands = tmdb._search(q, r["year"])
        top = cands[0] if cands else None
        if top:
            print(f"    q={q!r} -> id={top['id']} {top.get('original_title')} / {top.get('title')} {top.get('release_date','')[:10]}")
        else:
            print(f"    q={q!r} -> 无候选")
conn.close()
