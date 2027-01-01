# -*- coding: utf-8 -*-
"""清理 CSV 中 delete 类文件。dry-run 汇总，--apply 删除。"""
import os, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CSV = r"E:\系列电影\影片整理清单_明细.csv"
rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
dele = [r for r in rows if r["处理"] == "delete"]

by_ext = collections.Counter()
by_cat = collections.Counter()
missing, total_sz = 0, 0
for r in dele:
    p = r["路径"]
    ext = os.path.splitext(p)[1].lower() or "(无)"
    by_ext[ext] += 1
    by_cat[r["类别"]] += 1
    if os.path.isfile(p):
        total_sz += os.path.getsize(p)
    else:
        missing += 1

print(f"待删除条目: {len(dele)}  不存在: {missing}  合计 {total_sz/1024/1024:.1f} MB")
print("按类别:", dict(by_cat))
print("按扩展名:", dict(by_ext))

def apply():
    ok = fail = 0
    for r in dele:
        p = r["路径"]
        try:
            if os.path.isfile(p):
                os.remove(p); ok += 1
            else:
                fail += 1
        except OSError as e:
            fail += 1; print("  失败:", p, e)
    print(f"=== 删除完成: 成功 {ok}, 失败/不存在 {fail} ===")

if __name__ == "__main__":
    if "--apply" in sys.argv:
        apply()
