# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import tmdb

queries = [
    ("Star Trek The Motion Picture", 1979),
    ("Star Trek II The Wrath of Khan", 1982),
    ("Star Trek III The Search for Spock", 1984),
    ("Star Trek IV The Voyage Home", 1986),
    ("Star Trek V The Final Frontier", 1989),
    ("Star Trek VI The Undiscovered Country", 1991),
    ("Star Trek Generations", 1994),
    ("Star Trek First Contact", 1996),
    ("Star Trek Insurrection", 1998),
    ("Star Trek Nemesis", 2002),
    ("Star Trek", 2009),
    ("Star Trek Into Darkness", 2013),
    ("Star Trek Beyond", 2016),
    ("The Wandering Earth", 2019),
    ("The Wandering Earth II", 2023),
    ("Kung Fu Panda 3", 2016),
    ("Kung Fu Panda 4", 2024),
    ("Minions The Rise of Gru", 2022),
    ("The Conjuring 2", 2016),
    ("The Conjuring The Devil Made Me Do It", 2021),
    ("Extraction 2", 2023),
    ("Crazy Stone", 2006),
]
for q, y in queries:
    c = tmdb._search(q, y)
    if not c:
        print(f"[无结果] {q} ({y})"); continue
    m = c[0]
    print(f"{y} | {m.get('title')} / {m.get('original_title')} | {m.get('release_date','')[:10]} | id={m['id']}")
