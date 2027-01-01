# -*- coding: utf-8 -*-
"""核心：配置加载、SQLite、目录名解析。"""
import json, os, re, sqlite3, datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(BASE_DIR, "config.json")

with open(CFG_PATH, encoding="utf-8") as f:
    CFG = json.load(f)

VIDEO_EXT = set(CFG["video_ext"])
DB_PATH = os.path.join(BASE_DIR, CFG["db_path"])
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# 已知分组容器（非系列、非影片）
GROUP_CONTAINERS = {
    "0_史诗", "1_动画", "2_其他", "0_系列待整理", "0_独立动画片",
    "DC's Movie", "DC's Universe", "Marvel's Other",
    "Marvel's Universe", "Marvel's Universe TV", "X-Men",
}

# 已知电视剧容器目录（路径命中即视为剧集，不参与电影浏览）
TV_CONTAINERS = {"Marvel's Universe TV"}

# 字幕/附加目录，扫描时不下钻
SKIP_DIRS = {"subs", "subtitle", "subtitles", "font", "fonts", "extra", "extras",
             "behind the scenes", "sample", "samples", "trailer", "trailers",
             "featurettes", "featurette", "deleted scenes", "clip", "clips"}

YEAR_RE = re.compile(r"(19|20)\d{2}")
CJK_RE = re.compile(r"[一-鿿]")
EP_RE = re.compile(r"S\d{1,2}E\d{1,2}", re.I)
KANA_RE = re.compile(r"[぀-ヿ]")  # 平假名/片假名
HAN_RE = re.compile(r"[一-鿿]")
LAT_RE = re.compile(r"[A-Za-z]")

# 发布组杂质词（清理英文名兜底用）
RELEASE_NOISE = {
    "1080p", "720p", "2160p", "480p", "bluray", "webrip", "web-dl", "web dl",
    "hdrip", "bdrip", "remux", "x264", "x265", "h264", "h265", "hevc", "aac",
    "dts", "dts-hd", "atmos", "ac3", "mp3", "chinese", "english", "chi", "eng",
    "rarbg", "yts", "proper", "proper", "extended", "imax", "remastered", "unrated",
}


def is_cjk(s):
    return bool(CJK_RE.search(s))


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_conn()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS movies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folder TEXT UNIQUE,
            parent TEXT,
            source_root TEXT,
            rel_path TEXT,
            title_cn TEXT,
            title_en TEXT,
            year INTEGER,
            is_todo INTEGER DEFAULT 0,
            is_tv INTEGER DEFAULT 0,
            videos TEXT,
            scanned_at TEXT
        );
        CREATE TABLE IF NOT EXISTS meta (
            folder TEXT PRIMARY KEY,
            tmdb_id INTEGER,
            matched INTEGER DEFAULT 0,
            title TEXT,
            overview TEXT,
            poster TEXT,
            rating REAL,
            runtime INTEGER,
            genres TEXT,
            cast TEXT,
            director TEXT,
            updated_at TEXT
        );
        """
    )
    conn.commit()
    conn.close()


def parse_folder(name):
    """尽力从目录名解析 (year, en, cn, is_todo)。解析不出用原名兜底。"""
    raw = name
    is_todo = name.lower().startswith("todo") or "待下载" in name

    s = name
    # 剥 TODO 前缀
    s = re.sub(r"^TODO\.待下载\.", "", s, flags=re.I)
    s = re.sub(r"^TODO\.", "", s, flags=re.I)
    s = re.sub(r"^TODO\b", "", s, flags=re.I).strip(" .")

    # 剥开头编号前缀，如 M1. / M7-1. / BT1. / B1. / S1. / J11.x. / TV7.1.（短字母+数字）；纯英文单词不当前缀剥掉
    s = re.sub(r"^(?:[A-Za-z]{1,3}\d+(?:-\d+)?(?:\.x)?\.|TV\.Cosmic\.|TV\.)+", "", s)

    # 提取年份
    year = None
    m = YEAR_RE.search(s)
    if m:
        year = int(m.group(0))

    # 分段（点 / 空格 / 中划线混合）
    parts = [p for p in re.split(r"[.\s]+", s) if p]
    cn_parts, en_parts = [], []
    for p in parts:
        if is_cjk(p):
            cn_parts.append(p)
        else:
            low = p.lower().strip(".()[]")
            if low in RELEASE_NOISE or YEAR_RE.fullmatch(p):
                continue
            en_parts.append(p)

    cn = " ".join(cn_parts).strip()
    en = " ".join(en_parts).strip(" .-")
    # 清理英文尾部杂质
    en = re.sub(r"\b(1080p|720p|2160p|bluray|webrip|x264|x265|h264|hevc|aac|dts|rarbg)\b.*$", "", en, flags=re.I).strip(" .-")

    if not cn:
        cn = raw
    if not en:
        en = ""
    return {"year": year, "title_cn": cn, "title_en": en, "is_todo": is_todo}


def is_tv_folder(videos, name, folder=""):
    # 文件名带 SxxExx 季集标记（如 S01E03）
    if any(EP_RE.search(v) for v in videos):
        return True
    # 位于已知电视剧容器目录下
    if folder and any(tv in folder for tv in TV_CONTAINERS):
        return True
    # 目录名显式标注 Season
    if re.search(r"Season\s*\d", name, re.I):
        return True
    return False


def split_jp_zh_en(folder):
    """从目录名拆出 (中文译名, 日文原名, 英文)。日影目录常为 年份.日文.中文.英文 混合命名。"""
    base = os.path.basename(folder or "")
    base = re.sub(r"^TODO\.待下载\.|^TODO\.|^TODO\b", "", base, flags=re.I).strip(" .")
    base = re.sub(r"^(?:[A-Za-z]{1,3}\d+(?:-\d+)?(?:\.x)?\.|TV\.Cosmic\.|TV\.)+", "", base)
    base = re.sub(r"\([^)]*\)", " ", base)   # 去圆括号块，如 (2024)
    base = re.sub(r"\[[^\]]*\]", " ", base)  # 去方括号块，如 [1080p] [YTS.MX]
    segs = [p for p in re.split(r"[.\s]+", base) if p]
    zh, jp, en = [], [], []
    for s in segs:
        if YEAR_RE.fullmatch(s):
            continue
        if KANA_RE.search(s):
            jp.append(s)
        elif HAN_RE.search(s):
            zh.append(s)
        elif LAT_RE.search(s):
            low = s.lower().strip(".()[]")
            if re.fullmatch(r"[\d.]+", s):
                continue
            if low in RELEASE_NOISE:
                continue
            if any(mark in low for mark in ("yts", "rarbg", "mx", "flash")):
                continue
            en.append(s)
    return " ".join(zh), " ".join(jp), " ".join(en)


def now_str():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
