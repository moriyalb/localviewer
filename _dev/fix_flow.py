# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core, tmdb

conn = core.get_conn()
row = conn.execute("SELECT * FROM movies WHERE folder LIKE '%2024.Flow%'").fetchone()
print("本地:", row["title_cn"], "|", row["title_en"], "|", row["year"])
conn.execute("DELETE FROM meta WHERE folder=?", (row["folder"],))
conn.commit(); conn.close()

# 先用候选 + 新打分人工核验
merged = {}
for m in tmdb._search(row["title_en"], row["year"]) + tmdb._search(row["title_cn"], row["year"]):
    merged[m["id"]] = m
pick = tmdb._pick_best(list(merged.values()), row["title_en"], row["title_cn"], row["year"])
print("打分选中: id=", pick["id"], pick.get("original_title"), "/", pick.get("title"), pick.get("release_date"))

meta = tmdb.lookup(row["folder"], row["title_cn"], row["title_en"], row["year"])
print("最终匹配: id=", meta["tmdb_id"], "|", meta["title"], "| 评分", meta["rating"],
      "| 片长", meta["runtime"], "| 类型", meta["genres"], "| 导演", meta["director"])
print("简介:", (meta["overview"] or "")[:100])
