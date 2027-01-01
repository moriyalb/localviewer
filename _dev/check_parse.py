# -*- coding: utf-8 -*-
import core, collections
conn = core.get_conn()
rows = conn.execute("SELECT parent,title_cn,title_en,year,is_todo,source_root,folder FROM movies").fetchall()
print("总数:", len(rows))

print("\n--- 按来源 ---")
for k,v in collections.Counter(r["source_root"] for r in rows).most_common():
    print(f"  {v:4d}  {k}")

print("\n--- 按系列/分组(parent) 前 30 ---")
for k,v in collections.Counter(r["parent"] for r in rows if r["parent"]).most_common(30):
    print(f"  {v:4d}  {k}")

print("\n--- 缺年份条目数:", len([r for r in rows if not r['year']]))
for r in [x for x in rows if not x['year']][:15]:
    print("   ", r["folder"])

print("\n--- 漫画宇宙样例 ---")
for r in rows:
    if "漫画" in r["source_root"]:
        print(f"  [{r['parent']}] {r['year']} {r['title_cn']} | {r['title_en']}")
conn.close()
