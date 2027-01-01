# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tmdb

titles = [
    ("Project Hail Mary", 2026),
    ("Spider-Man Brand New Day", 2026),
    ("The Cat in the Hat", 2026),
    ("The Mandalorian and Grogu", 2026),
    ("The Odyssey", 2026),
    ("Toy Story 5", 2026),
    ("Batman Knightfall Knightquest", 2026),
    ("You Can See Everything", 2026),
]
for t, y in titles:
    c = tmdb._search(t, y)
    print("="*90)
    print(f"QUERY: {t} ({y})")
    for m in c[:4]:
        print(f"  id={m['id']} {m.get('release_date','')[:10]} | {m.get('title')} / {m.get('original_title')} | pop={m.get('popularity')}")
