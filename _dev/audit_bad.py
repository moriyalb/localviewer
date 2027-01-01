# -*- coding: utf-8 -*-
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

ROOTS = [r"E:\电影", r"E:\系列电影", r"E:\漫画宇宙电影", r"Y:\电影"]
YEAR_DIR = re.compile(r"^(19|20)\d{2}$")
BRACKET = re.compile(r"[\[\(][^\]\)]*[\]\)]")
RELEASE_NOISE = re.compile(r"(1080p|720p|2160p|480p|bluray|web-?rip|web-dl|hdrip|bdrip|remux|x264|x265|h264|h265|hevc|\baac\b|\bdts\b|atmos|ac3|\bmp3\b|\byts\b|rarbg|imax|remastered|unrated|proper|flash|yify|neo-noir|neonoir)", re.I)
KOREAN = re.compile(r"[가-힯]")
containers = set(core.GROUP_CONTAINERS) | {"Marvel's Universe TV"}

def flags(name):
    s = re.sub(r"^TODO\.待下载\.|^TODO\.|^TODO\b", "", name, flags=re.I).strip(" .")
    hy = bool(core.YEAR_RE.search(s))
    hname = bool(core.LAT_RE.search(s) or core.KANA_RE.search(s) or KOREAN.search(s))
    brackets = BRACKET.findall(name)
    noise = bool(RELEASE_NOISE.search(s))
    return hy, hname, brackets, noise

def walk(d, out):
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
    in_container = name in containers or YEAR_DIR.match(name) or ("系列" in name)
    if vids and not in_container:
        hy, hname, brackets, noise = flags(name)
        reasons = []
        if not hy: reasons.append("缺年份")
        if not hname: reasons.append("缺原名")
        if brackets: reasons.append(f"残留括号{brackets}")
        if noise: reasons.append("残留杂质")
        if reasons: out.append((d, reasons))
    for s in dirs: walk(os.path.join(d, s), out)

out = []
for r in ROOTS:
    if os.path.isdir(r): walk(r, out)
print(f"不规范目录 {len(out)}\n")
for d, rs in out:
    print(f"  [{','.join(rs)}] {d}")
