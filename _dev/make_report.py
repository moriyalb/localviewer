# -*- coding: utf-8 -*-
"""只读审计 -> 生成 清单.md + 明细.csv（不做任何改动）。"""
import os, re, sys, csv, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

ROOTS = [r"E:\电影", r"E:\系列电影", r"E:\漫画宇宙电影", r"Y:\电影"]
SUB_EXT = {".srt", ".ass", ".ssa", ".sub", ".idx", ".vtt", ".sup", ".pgs"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".ico"}
YEAR_DIR = re.compile(r"^(19|20)\d{2}$")
BRACKET = re.compile(r"[\[\(][^\]\)]*[\]\)]")
RELEASE_NOISE = re.compile(r"(1080p|720p|2160p|480p|bluray|web-?rip|web-dl|hdrip|bdrip|remux|x264|x265|h264|h265|hevc|\baac\b|\bdts\b|atmos|ac3|\bmp3\b|\byts\b|rarbg|imax|remastered|unrated|proper|yify|neo-noir|neonoir|vxt|fgt|japhson|ztorrenter|tomcat12|empathy|nogrp|tepes|galaxytv|eztv|flux)", re.I)
KOREAN = re.compile(r"[가-힯]")
SAMPLE_RE = re.compile(r"\b(sample|trailer|teaser|clip|preview|demo)\b", re.I)
EP_RE = re.compile(r"S\d{1,2}E\d{1,2}", re.I)
TV = {"Marvel's Universe TV"}
SELF_FILES = {"影片整理清单.md", "影片整理清单_明细.csv"}
containers = set(core.GROUP_CONTAINERS) | TV

bad_dirs, bare, junk, samples = [], [], [], []

def is_tv_path(name, path):
    return name in TV or bool(EP_RE.search(path))

def classify_junk(ext, f, fp):
    low = f.lower()
    if ext == ".exe":
        return "删-发布组程序", "delete"
    if ext == ".txt":
        return "删-站点说明/readme", "delete"
    if ext in IMG_EXT:
        return "删-刮图/站点图缓存", "delete"
    if ext == ".xml":
        return "删-刮图元数据(movie.xml)", "delete"
    if ext == ".bc!":
        return "删-迅雷未完成残留", "delete"
    if ext == ".lnk":
        return "删-快捷方式", "delete"
    if ext == ".bak":
        return "删-字幕备份", "delete"
    if ext == ".torrent":
        return "保留-种子文件", "keep"
    if ext == ".nfo":
        return "保留-发行信息nfo", "keep"
    if ext in (".vob", ".bup", ".ifo"):
        return "保留-DVD原盘结构", "keep"
    if ext == ".rm":
        return "保留-旧格式正片", "keep"
    if ext == ".md":
        return "保留-清单/规则文档", "keep"
    if ext == ".docx":
        return "人工确认-文档", "review"
    if ext == ".srt1111111":
        return "修正-字幕扩展名错误", "fix"
    return "人工确认-未识别", "review"

def walk(d):
    try: entries = os.listdir(d)
    except (OSError, PermissionError): return
    files, dirs = [], []
    for e in entries:
        full = os.path.join(d, e)
        try:
            if os.path.isdir(full):
                if e.lower() not in core.SKIP_DIRS: dirs.append(e)
            else: files.append(e)
        except OSError: continue
    vids = [f for f in files if os.path.splitext(f)[1].lower() in core.VIDEO_EXT]
    name = os.path.basename(d)
    in_container = name in containers or bool(YEAR_DIR.match(name)) or ("系列" in name)
    tv = is_tv_path(name, d)

    # 裸视频
    if in_container:
        for v in vids:
            if not EP_RE.search(v):
                fp = os.path.join(d, v)
                bare.append((fp, os.path.getsize(fp), d))

    # 命名审计（非容器）
    if vids and not in_container:
        s = re.sub(r"^TODO\.待下载\.|^TODO\.|^TODO\b", "", name, flags=re.I).strip(" .")
        hy = bool(core.YEAR_RE.search(s))
        hname = bool(core.LAT_RE.search(s) or core.KANA_RE.search(s) or KOREAN.search(s))
        brackets = BRACKET.findall(name)
        noise = bool(RELEASE_NOISE.search(s))
        reasons = []
        if brackets: reasons.append(f"残留括号块{brackets}")
        if noise: reasons.append("残留资源杂质(分辨率/编码/发布组)")
        if not hy: reasons.append("缺年份")
        if not hname: reasons.append("缺原名(国产/数字片名可忽略)")
        if reasons:
            bad_dirs.append((d, reasons, tv))

    # 无用内容
    for f in files:
        if f in SELF_FILES: continue
        ext = os.path.splitext(f)[1].lower()
        fp = os.path.join(d, f)
        try: sz = os.path.getsize(fp)
        except OSError: sz = 0
        if ext in core.VIDEO_EXT:
            if not tv and (SAMPLE_RE.search(f) or sz < 120*1024*1024):
                samples.append((fp, sz, bool(SAMPLE_RE.search(f))))
        elif ext in SUB_EXT:
            continue
        else:
            cat, act = classify_junk(ext, f, fp)
            junk.append((fp, sz, cat, act))

    for sub in dirs:
        walk(os.path.join(d, sub))

for r in ROOTS:
    if os.path.isdir(r): walk(r)

# 汇总
by_act = collections.Counter(a for _,_,_,a in junk)
by_cat = collections.Counter(c for _,_,c,_ in junk)
print("裸视频:", len(bare))
print("不规范目录:", len(bad_dirs), " 其中剧集:", sum(t for _,_,t in bad_dirs))
print("小样/小视频:", len(samples))
print("无用内容:", len(junk), dict(by_act))

# ---- 写 CSV ----
out_csv = r"E:\系列电影\影片整理清单_明细.csv"
with open(out_csv, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["类别", "处理", "大小MB", "路径", "备注"])
    for fp, sz, cat, act in junk:
        w.writerow(["杂项-"+cat, act, round(sz/1024/1024,2), fp, ""])
    for fp, sz, hint in samples:
        w.writerow(["小样/小视频", "人工确认", round(sz/1024/1024,2), fp, "文件名含小样" if hint else "体积偏小,需确认"])
    for d, reasons, tv in bad_dirs:
        w.writerow(["命名不规范", "重命名", "", d, "; ".join(reasons) + (" [剧集]" if tv else "")])
    for fp, sz, d in bare:
        w.writerow(["裸视频-未建目录", "建目录归档", round(sz/1024/1024,2), fp, "同目录字幕一并移入"])
print("CSV ->", out_csv)

# ---- 写 MD ----
def root_of(p):
    for r in ROOTS:
        if p.startswith(r): return r
    return "其他"

groups = collections.defaultdict(list)
for d, reasons, tv in bad_dirs:
    groups[root_of(d)].append((d, reasons, tv))
bare_g = collections.defaultdict(list)
for fp, sz, d in bare: bare_g[root_of(fp)].append((fp, sz))
junk_g = collections.defaultdict(list)
for fp, sz, cat, act in junk: junk_g[root_of(fp)].append((fp, sz, cat, act))
samp_g = collections.defaultdict(list)
for fp, sz, h in samples: samp_g[root_of(fp)].append((fp, sz, h))

lines = ["# 影片整理清单（只读扫描，未做任何改动）", ""]
lines += [f"- 扫描范围：{', '.join(ROOTS)}", ""]
lines += ["## 一、汇总", ""]
lines += [f"| 项目 | 数量 |", "|---|---|"]
lines += [f"| 命名不规范目录 | {len(bad_dirs)}（其中剧集 {sum(t for _,_,t in bad_dirs)}，暂不处理） |"]
lines += [f"| 裸视频（未建目录） | {len(bare)} |"]
lines += [f"| 小样/偏小视频 | {len(samples)} |"]
lines += [f"| 无用内容合计 | {len(junk)}（建议删 {by_act.get('delete',0)}，保留 {by_act.get('keep',0)}，人工确认 {by_act.get('review',0)}，修正 {by_act.get('fix',0)}） |", ""]

lines += ["## 二、裸视频（未建目录，建议建目录后把视频+字幕一并移入）", ""]
for r in ROOTS:
    if bare_g[r]:
        lines.append(f"### {r}")
        for fp, sz in bare_g[r]:
            lines.append(f"- `{fp}`（{sz/1024/1024:.0f} MB）")
        lines.append("")

lines += ["## 三、命名不规范目录", ""]
lines += ["> 主要是目录名残留资源杂质（分辨率/编码/发布组/方括号块）；“缺原名”多为国产片或纯数字片名，按规则可保留。剧集目录单独标注。", ""]
for r in ROOTS:
    if groups[r]:
        lines.append(f"### {r}")
        for d, reasons, tv in groups[r]:
            tag = " **[剧集-暂不处理]**" if tv else ""
            lines.append(f"- `{d}`{tag}  —— {'; '.join(reasons)}")
        lines.append("")

lines += ["## 四、小样 / 偏小视频（人工确认后处理）", ""]
for r in ROOTS:
    if samp_g[r]:
        lines.append(f"### {r}")
        for fp, sz, h in samp_g[r]:
            lines.append(f"- {sz/1024/1024:.1f} MB {'[文件名含小样]' if h else '[体积偏小,需确认]'} `{fp}`")
        lines.append("")

lines += ["## 五、无用内容分类", ""]
for act, label in [("delete", "建议删除"), ("keep", "建议保留"), ("review", "人工确认"), ("fix", "需修正")]:
    items = [x for x in junk if x[3] == act]
    if not items: continue
    lines.append(f"### {label}（{len(items)}）")
    cat_cnt = collections.Counter(c for _,_,c,_ in items)
    lines.append("｜".join(f"{c} {n}" for c,n in cat_cnt.items()))
    lines.append("")

lines += ["## 六、建议删除明细（按目录）", ""]
for r in ROOTS:
    del_items = [x for x in junk_g[r] if x[3] == "delete"]
    if not del_items: continue
    lines.append(f"### {r}（{len(del_items)}）")
    for fp, sz, cat, act in del_items:
        lines.append(f"- [{cat}] `{fp}`")
    lines.append("")

lines += ["## 七、保留 / 人工确认明细", ""]
for r in ROOTS:
    keep = [x for x in junk_g[r] if x[3] in ("keep", "review", "fix")]
    if not keep: continue
    lines.append(f"### {r}")
    for fp, sz, cat, act in keep:
        lines.append(f"- [{cat}] `{fp}`（{sz/1024/1024:.1f} MB）")
    lines.append("")

out_md = r"E:\系列电影\影片整理清单.md"
with open(out_md, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("MD ->", out_md)
