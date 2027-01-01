# -*- coding: utf-8 -*-
import json, os, requests, sys

BASE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(BASE, "config.json"), encoding="utf-8"))
key = cfg["tmdb_api_key"]
proxies = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}

url = "https://api.themoviedb.org/3/search/movie"
params = {"api_key": key, "query": "Batman", "year": 1989, "language": cfg["tmdb_language"]}
try:
    r = requests.get(url, params=params, timeout=15, proxies=proxies)
    print("status:", r.status_code)
    if r.status_code == 200:
        data = r.json()
        print("total:", data.get("total_results"))
        for m in data.get("results", [])[:3]:
            print("-" * 30)
            print("id:", m["id"], "| title:", m.get("title"), "| orig:", m.get("original_title"))
            print("date:", m.get("release_date"), "| rating:", m.get("vote_average"), "| poster:", m.get("poster_path"))
            print("overview:", (m.get("overview") or "")[:80])
    else:
        print(r.text[:300])
except Exception as e:
    print("ERR:", type(e).__name__, e)
