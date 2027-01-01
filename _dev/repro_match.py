# -*- coding: utf-8 -*-
import os, sys, json, requests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

key = core.CFG["tmdb_api_key"]
proxies = {"http": core.CFG["proxy"], "https": core.CFG["proxy"]}

def search(query, year):
    r = requests.get("https://api.themoviedb.org/3/search/movie",
                      params={"api_key": key, "query": query, "year": year,
                              "language": core.CFG["tmdb_language"]},
                      proxies=proxies, timeout=12)
    return r.json().get("results", [])

for q in ["超人", "Superman"]:
    print("=" * 50)
    print("query:", q, "year:2025")
    for m in search(q, 2025)[:8]:
        print(f"  id={m['id']} {m.get('release_date')} | {m.get('title')} | {m.get('original_title')} | pop={m.get('popularity'):.1f}")
