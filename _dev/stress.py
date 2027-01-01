# -*- coding: utf-8 -*-
import os, sys, time, threading, urllib.request, json
BASE = "http://127.0.0.1:5000"
results = {"ok": 0, "fail": 0, "ms": []}
lock = threading.Lock()

def get(url):
    t = time.time()
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            r.read()
        return True, (time.time()-t)*1000
    except Exception as e:
        return False, f"{type(e).__name__}"

def worker(url):
    ok, info = get(url)
    with lock:
        results["ok" if ok else "fail"] += 1
        if ok: results["ms"].append(info)

# 先拿电影列表
items = json.load(urllib.request.urlopen(BASE+"/api/movies", timeout=10))["items"]
ids = [x["id"] for x in items[:20]]
poster = next((x["poster_url"] for x in items if x["poster_url"]), None)

threads = []
for _ in range(10):
    threads.append(threading.Thread(target=worker, args=(BASE+"/api/movies",)))
for i in ids:
    threads.append(threading.Thread(target=worker, args=(BASE+f"/api/movie/{i}",)))
if poster:
    for _ in range(10):
        threads.append(threading.Thread(target=worker, args=(BASE+poster,)))

t0 = time.time()
for th in threads: th.start()
for th in threads: th.join()
tot = (time.time()-t0)*1000
ms = sorted(results["ms"])
print(f"并发 {len(threads)}: ok={results['ok']} fail={results['fail']} 总耗时={tot:.0f}ms")
if ms: print(f"  本地请求 P50={ms[len(ms)//2]:.0f}ms 最大={ms[-1]:.0f}ms")
