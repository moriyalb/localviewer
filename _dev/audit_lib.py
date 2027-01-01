# -*- coding: utf-8 -*-
"""只读审计：命名不规范目录、裸视频、无用内容。先汇总统计。"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

ROOTS = [r"E:\电影", r"E:\系列电影", r"E:\漫画宇宙电影", r"Y:\电影"]
SUB_EXT = {".srt", ".ass", ".ssa", ".sub", ".idx", ".vtt", ".sup", ".pgs"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".ico"}
OTHER_EXT = {".txt", ".nfo", ".url", ".torrent", ".dat", ".exe", ".html", ".ini", ".xml", ".log", ".md", ".zip", ".rar", ".7z"}

YEAR_DIR = re.compile(r"^(19|20)\d{2}$")
BRACKET = re.compile(r"[\[\(][^\]\)]*[\]\)]")
RELEASE_NOISE = re.compile(r"(1080p|720p|2160p|480p|bluray|web-?rip|web-dl|hdrip|bdrip|remux|x264|x265|h264|h265|hevc|\baac\b|\bdts\b|atmos|ac3|\bmp3\b|\byts\b|rarbg|imax|remastered|unrated|proper|flash|mx\b|yify|neo-noir|neonoir)", re.I)
SAMPLE_HINT = re.compile(r"(sample|trailer|teaser|clip|preview|demo|宣传|预告|片段|小样)", re.I)
KOREAN = re.compile(r"[가-힯]")

def is_year_dir(name):
    return bool(YEAR_DIR.match(name))

def parse_flags(name):
    s = re.sub(r"^TODO\.待下载\.|^TODO\.|^TODO\b", "", name, flags=re.I).strip(" .")
    has_year = bool(core.YEAR_RE.search(s))
    has_lat = bool(core.LAT_RE.search(s))
    has_kana = bool(core.KANA_RE.search(s))
    has_ko = bool(KOREAN.search(s))
    has_cjk = bool(core.CJK_RE.search(s))
    has_name = has_lat or has_kana or has_ko
    brackets = BRACKET.findall(name)
    noise = bool(RELEASE_NOISE.search(s))
    return has_year, has_name, has_cjk, brackets, noise

def audit():
    bare_videos = []          # 裸视频（容器/年份/系列目录根下）
    bad_dirs = []             # 命名不规范影片目录
    small_videos = []         # 疑似小样/预告
    junk_by_ext = {}          # 其他文件统计
    junk_records = []         # 非视频非字幕明细
    containers = set(core.GROUP_CONTAINERS)

    def walk(d, root, depth):
        try:
            entries = os.listdir(d)
        except (OSError, PermissionError):
            return
        files, dirs = [], []
        for e in entries:
            full = os.path.join(d, e)
            try:
                if os.path.isdir(full):
                    if e.lower() not in core.SKIP_DIRS:
                        dirs.append(e)
                else:
                    files.append(e)
            except OSError:
                continue
        vids = [f for f in files if os.path.splitext(f)[1].lower() in core.VIDEO_EXT]
        name = os.path.basename(d)
        in_container = (name in containers) or is_year_dir(name) or ("系列" in name)

        # 裸视频：位于 年份/容器/系列 目录根下
        if in_container and vids:
            for v in vids:
                bare_videos.append((os.path.join(d, v), os.path.getsize(os.path.join(d, v))))

        # 影片目录（非容器、含视频）做命名审计
        if vids and not in_container:
            hy, hname, hcjk, brackets, noise = parse_flags(name)
            reasons = []
            if not hy: reasons.append("缺年份")
            if not hname: reasons.append("缺原名(拉丁/假名/谚文)")
            if brackets: reasons.append(f"残留括号块{brackets}")
            if noise: reasons.append("残留资源杂质(分辨率/编码/发布组)")
            if reasons:
                bad_dirs.append((d, reasons, vids))

        # 无用内容扫描（非 subs 跳过目录）
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            fp = os.path.join(d, f)
            try:
                sz = os.path.getsize(fp)
            except OSError:
                sz = 0
            if ext in core.VIDEO_EXT:
                if not in_container:  # 小视频/小样
                    if SAMPLE_HINT.search(f) or sz < 200 * 1024 * 1024:
                        small_videos.append((fp, sz, SAMPLE_HINT.search(f) is not None))
            elif ext in SUB_EXT:
                continue
            elif ext in IMG_EXT:
                junk_by_ext[ext] = junk_by_ext.get(ext, 0) + 1
                junk_records.append((fp, sz, "图片"))
            elif ext in OTHER_EXT:
                junk_by_ext[ext] = junk_by_ext.get(ext, 0) + 1
                junk_records.append((fp, sz, "其他文件"))
            else:
                junk_by_ext[ext or "(无扩展名)"] = junk_by_ext.get(ext or "(无扩展名)", 0) + 1
                junk_records.append((fp, sz, "未识别"))

        for sub in dirs:
            walk(os.path.join(d, sub), root, depth + 1)

    for root in ROOTS:
        if os.path.isdir(root):
            walk(root, root, 0)
        else:
            print("跳过(不存在):", root)

    print("=== 汇总 ===")
    print(f"裸视频(未建目录): {len(bare_videos)}")
    print(f"命名不规范目录: {len(bad_dirs)}")
    print(f"疑似小样/小视频: {len(small_videos)}")
    print(f"无用内容条目: {len(junk_records)}  按扩展名: {junk_by_ext}")

    # 小视频大小分布
    small_videos.sort(key=lambda x: x[1])
    print("\n=== 最小的 15 个视频 ===")
    for fp, sz, hint in small_videos[:15]:
        print(f"  {sz/1024/1024:7.1f}MB {'[小样名]' if hint else ''} {fp}")

if __name__ == "__main__":
    audit()
