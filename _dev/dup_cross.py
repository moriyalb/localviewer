# -*- coding: utf-8 -*-
"""跨盘重复电影扫描：对比 E 盘与 Y 盘，按 年份+规范化片名 分组，出清单供人工决定保留哪边。
只读扫描，不删除、不移动。"""
import os, re, sys, json, csv, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

OUT_MD = r"E:\系列电影\跨盘重复电影清单.md"
OUT_CSV = r"E:\系列电影\跨盘重复电影清单_明细.csv"

NOISE = {"the", "a", "an", "of", "and", "to", "in", "part", "ii", "iii", "iv",
         "1", "2", "3", "4", "one", "two", "three", "four"}
VER_RE = re.compile(r"(2160p|1080p|720p|480p|bluray|web-?dl|webrip|hdrip|bdrip|remux|"
                    r"x264|x265|h264|h265|hevc|aac|dts|atmos|ac3|mkv|mp4|avi|rmvb)", re.I)


def norm(s):
    if not s:
        return ""
    s = s.lower()
    s = re.sub(r"[\s.\-_()\[\]【】:：,，'’!?！？·]+", "", s)
    return s


def key_of(row):
    year = row["year"]
    cn = norm(row["title_cn"] or "")
    en = norm(row["title_en"] or "")
    # 兜底：cn 里若混了大量字母（解析兜底成目录名），用 en
    cn_han = len(re.findall(r"[一-鿿]", cn))
    if cn_han == 0:
        k = (year, en) if en else None
    else:
        k = (year, cn)
        if not en:
            k = (year, cn)
    return k


def drive_of(folder):
    return folder[:1].upper()


def vid_stats(folder):
    """返回 (视频文件列表, 总字节, 版本线索集合)。"""
    vids, total, vers = [], 0, set()
    if not os.path.isdir(folder):
        return vids, total, vers
    try:
        for f in os.listdir(folder):
            fp = os.path.join(folder, f)
            if os.path.isfile(fp) and os.path.splitext(f)[1].lower() in core.VIDEO_EXT:
                vids.append(f)
                try:
                    total += os.path.getsize(fp)
                except OSError:
                    pass
                for m in VER_RE.findall(f):
                    vers.add(m.lower())
    except OSError:
        pass
    return vids, total, vers


def mb(n):
    return n / 1024 / 1024


def main():
    conn = core.get_conn()
    rows = conn.execute(
        "SELECT folder, parent, source_root, title_cn, title_en, year, videos, is_todo, is_tv "
        "FROM movies WHERE is_tv=0 AND is_todo=0"
    ).fetchall()
    conn.close()

    groups = collections.defaultdict(list)
    no_key = []
    for r in rows:
        k = key_of(r)
        if not k or not k[1]:
            no_key.append(r)
            continue
        groups[k].append(r)

    cross, same = [], []
    for k, items in groups.items():
        drives = {drive_of(i["folder"]) for i in items}
        if len(items) < 2:
            continue
        if "E" in drives and "Y" in drives:
            cross.append((k, items))
        elif len(drives) == 1:
            same.append((k, items))

    # 补充磁盘统计
    def enrich(items):
        out = []
        for i in items:
            vids, total, vers = vid_stats(i["folder"])
            out.append({"row": i, "vids": vids, "size": total, "vers": vers})
        out.sort(key=lambda x: -x["size"])
        return out

    def same_release(enriched):
        """两边视频文件名集合相同、总大小差<5% 视为同版副本。"""
        if len(enriched) < 2:
            return False
        names = {tuple(sorted(e["vids"])) for e in enriched}
        sizes = [e["size"] for e in enriched if e["size"] > 0]
        if len(names) == 1 and len(sizes) == 2:
            lo, hi = min(sizes), max(sizes)
            return lo / hi > 0.95
        return False

    cross.sort(key=lambda g: (g[0][0] or 0, g[0][1]))
    same.sort(key=lambda g: (g[0][0] or 0, g[0][1]))

    # ---- CSV ----
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["类别", "年份", "片名", "盘符", "大小MB", "版本线索", "目录路径", "视频文件"])
        for k, items in cross:
            year, name = k
            for e in enrich(items):
                r = e["row"]
                w.writerow(["跨盘重复", year, name, drive_of(r["folder"]),
                            f"{mb(e['size']):.1f}", "/".join(sorted(e["vers"])),
                            r["folder"], " | ".join(e["vids"])])
        for k, items in same:
            year, name = k
            for e in enrich(items):
                r = e["row"]
                w.writerow(["同盘重复", year, name, drive_of(r["folder"]),
                            f"{mb(e['size']):.1f}", "/".join(sorted(e["vers"])),
                            r["folder"], " | ".join(e["vids"])])

    # ---- MD ----
    def side_block(e):
        r = e["row"]
        d = drive_of(r["folder"])
        vers = "/".join(sorted(e["vers"])) or "-"
        lines = [f"  - [{d}盘] {mb(e['size']):.0f}MB  版本:{vers}",
                 f"    `{r['folder']}`"]
        for v in e["vids"]:
            lines.append(f"    · {v}")
        return "\n".join(lines)

    lines = ["# 跨盘重复电影清单（E 盘 ↔ Y 盘）", "",
             f"- 扫描条目（非剧集、非待下载预留）：{len(rows)}",
             f"- 跨盘重复组数：**{len(cross)}**",
             f"- 同盘内重复组数（供参考）：{len(same)}",
             "- 判定键：年份 + 规范化中文译名（无中文则用英文原名）；同名同年可能误配，请按视频文件名核对。",
             "- 本清单仅扫描，未做任何删除/移动。", ""]

    lines += ["## 一、跨盘重复（E 盘与 Y 盘各有一份）", ""]
    for k, items in cross:
        year, name = k
        en = next((i["title_en"] for i in items if i["title_en"]), "")
        enr = enrich(items)
        tag = "同版副本（文件名/大小一致，删一边即可）" if same_release(enr) else "异版（两边版本/编码不同，需选留哪版）"
        lines.append(f"### {year or '????'} · {name}" + (f"（{en}）" if en else "") + f"　【{tag}】")
        for e in enr:
            lines.append(side_block(e))
        lines.append("")

    lines += ["## 二、同盘内重复（同一盘符下多份，供参考）", ""]
    for k, items in same:
        year, name = k
        enr = enrich(items)
        tag = "同版副本" if same_release(enr) else "异版"
        lines.append(f"### {year or '????'} · {name}　【{tag}】")
        for e in enr:
            lines.append(side_block(e))
        lines.append("")

    if no_key:
        lines += ["## 三、未参与匹配（片名/年份缺失，人工看一眼）", ""]
        for i in no_key:
            lines.append(f"- [{drive_of(i['folder'])}盘] {i['folder']}")
        lines.append("")

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"跨盘重复 {len(cross)} 组，同盘重复 {len(same)} 组，未识别键 {len(no_key)} 条")
    print("MD:", OUT_MD)
    print("CSV:", OUT_CSV)


if __name__ == "__main__":
    main()
