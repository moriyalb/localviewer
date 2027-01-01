# -*- coding: utf-8 -*-
import json, os, requests, sys

BASE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
key = cfg["tmdb_api_key"]

url = "https://api.themoviedb.org/3/search/movie"
params = {"api_key": key, "query": "Batman", "year": 1989, "language": cfg["tmdb_language"]}
r = requests.get(url, params=params, timeout=15)
print("status:", r.status_code)
if r.status_code != 200:
    print(r.text[:300]); sys.exit(1)
data = r.json()
print("total:", data.get("total_results"))
for m in data.get("results", [])[:3]:
    print("-" * 40)
    print("id:", m["id"])
    print("title:", m.get("title"))
    print("orig:", m.get("original_title"))
    print("year:", m.get("release_date"))
    print("rating:", m.get("vote_average"))
    print("poster:", m.get("poster_path"))
    print("overview:", (m.get("overview") or "")[:80])
