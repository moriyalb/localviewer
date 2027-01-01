# -*- coding: utf-8 -*-
"""播放器辅助：路径安全校验、兼容性判定、字幕发现与格式转换。

兼容性先用 ffprobe 读真实编码；探测不到再退回扩展名 + 文件名关键词粗判。
"""
import os, re, json, shutil, subprocess
import core

ROOTS = [os.path.normpath(r) for r in core.CFG["roots"]]

DIRECT_CONTAINERS = {".mp4", ".mov", ".m4v", ".webm"}
TRANSCODE_CONTAINERS = {".mkv", ".avi", ".rmvb", ".wmv", ".flv", ".ts", ".m2ts", ".mpg", ".mpeg"}
SUB_EXT = {".srt", ".ass", ".ssa", ".vtt", ".sub", ".idx"}

BAD_VCODEC = {"x265", "h265", "hevc", "av1", "vp9"}
GOOD_VCODEC = {"x264", "h264"}
BAD_ACODEC = {"dts", "ac3", "eac3", "truehd", "flac", "opus"}


def _norm(p):
    return os.path.normpath(os.path.abspath(p))


def safe_in_roots(folder):
    """folder 必须落在某扫描根目录内，返回规范化路径；非法返回 None。"""
    if not folder:
        return None
    n = _norm(folder)
    for r in ROOTS:
        if n == r or n.startswith(r + os.sep):
            return n
    return None


def resolve_video(folder, video):
    """返回安全的视频绝对路径，非法/不存在返回 None。"""
    fn = safe_in_roots(folder)
    if not fn:
        return None
    base = os.path.basename(video or "")
    if not base or base in (".", ".."):
        return None
    fp = os.path.join(fn, base)
    if _norm(fp) != os.path.join(fn, base):
        return None
    return fp if os.path.isfile(fp) else None


def resolve_subtitle(folder, sub_file):
    """返回安全的字幕绝对路径，sub_file 允许相对子路径；非法返回 None。"""
    fn = safe_in_roots(folder)
    if not fn:
        return None
    fp = os.path.join(fn, sub_file)
    n = _norm(fp)
    if not n.startswith(fn + os.sep):
        return None
    return n if os.path.isfile(n) else None


def read_subtitle_text(fp):
    """按编码探测读取字幕文本：覆盖 UTF-8/带 BOM、UTF-16、GB18030。"""
    with open(fp, "rb") as f:
        raw = f.read()
    for enc in ("utf-8-sig", "utf-16", "gb18030", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


# ---------- FFmpeg / ffprobe 定位 ----------

def _bin_candidates():
    cands = [os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links")]
    pkg_root = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages")
    if os.path.isdir(pkg_root):
        for d in os.listdir(pkg_root):
            if "ffmpeg" in d.lower():
                for sub in os.listdir(os.path.join(pkg_root, d)):
                    cands.append(os.path.join(pkg_root, d, sub, "bin"))
    cands.append(os.path.join(core.BASE_DIR, "third_party", "ffmpeg", "bin"))
    return cands


def _which(name):
    p = shutil.which(name)
    if p:
        return p
    for d in _bin_candidates():
        exe = os.path.join(d, name + ".exe")
        if os.path.isfile(exe):
            return exe
    return None


def ffmpeg_bin():
    return _which("ffmpeg")


def ffprobe_bin():
    return _which("ffprobe")


def probe_codec(fp):
    """用 ffprobe 读真实编码，失败返回 None。"""
    pb = ffprobe_bin()
    if not pb or not fp or not os.path.isfile(fp):
        return None
    try:
        out = subprocess.run(
            [pb, "-v", "error", "-print_format", "json", "-show_streams", fp],
            capture_output=True, timeout=20, encoding="utf-8", errors="replace",
        )
        meta = json.loads(out.stdout or "{}")
        v = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), None)
        a = next((s for s in meta.get("streams", []) if s.get("codec_type") == "audio"), None)
        return {
            "vcodec": (v or {}).get("codec_name", ""),
            "acodec": (a or {}).get("codec_name", ""),
            "width": (v or {}).get("width"),
            "height": (v or {}).get("height"),
        }
    except Exception:
        return None


_probe_cache = {}


def probe_codec_cached(fp):
    """ffprobe 结果内存缓存，避免每次打开详情重复探测。"""
    if fp not in _probe_cache:
        _probe_cache[fp] = probe_codec(fp)
    return _probe_cache[fp]


GOOD_VCODEC = {"h264", "avc1"}
GOOD_ACODEC = {"aac", "mp3", "mp3float", "opus"}
BAD_ACODEC = {"dts", "ac3", "eac3", "truehd", "flac", "vorbis", "pcm_s16le", "pcm_s24le"}


def assess(video, probe=None):
    """判定浏览器可否直链播放。probe 为 probe_codec() 的结果，优先真实编码。"""
    low = (video or "").lower()
    ext = os.path.splitext(video)[1].lower()
    reasons = []
    direct = True

    if ext in TRANSCODE_CONTAINERS:
        direct = False
        reasons.append(f"容器 {ext} 移动端兼容性差")
    elif ext not in DIRECT_CONTAINERS:
        direct = False
        reasons.append(f"容器 {ext} 不在直链白名单")

    vcodec, acodec = "", ""
    if probe:
        vcodec = (probe.get("vcodec") or "").lower()
        acodec = (probe.get("acodec") or "").lower()
        if vcodec and vcodec not in GOOD_VCODEC:
            direct = False
            reasons.append(f"视频编码 {vcodec} 浏览器支持不定")
        if acodec and acodec not in GOOD_ACODEC:
            direct = False
            reasons.append(f"音频编码 {acodec} 浏览器支持有限")
    else:
        vbad = next((t for t in BAD_VCODEC if t in low), None)
        vgood = next((t for t in GOOD_VCODEC if t in low), None)
        abad = next((t for t in BAD_ACODEC if t in low), None)
        vcodec = vbad or vgood or "unknown"
        acodec = abad or "aac/unknown"
        if vbad:
            direct = False
            reasons.append(f"视频编码 {vbad} 建议转码")
        if abad:
            direct = False
            reasons.append(f"音频编码 {abad} 浏览器支持有限")

    return {
        "ext": ext,
        "vcodec": vcodec,
        "acodec": acodec,
        "direct": direct,
        "reason": "；".join(reasons) or "可尝试直链播放",
    }


def find_subtitles(folder, video):
    """扫描目录内字幕，与视频同名的优先。返回 [{file, ext, match}]。"""
    fn = safe_in_roots(folder)
    if not fn:
        return []
    stem = os.path.splitext(os.path.basename(video or ""))[0].lower()
    out = []
    try:
        for dp, _, fns in os.walk(fn):
            for f in fns:
                e = os.path.splitext(f)[1].lower()
                if e in SUB_EXT:
                    rel = os.path.relpath(os.path.join(dp, f), fn)
                    same = os.path.splitext(f)[0].lower().startswith(stem)
                    out.append({"file": rel, "ext": e, "match": same})
    except OSError:
        pass
    out.sort(key=lambda x: (not x["match"], x["file"]))
    return out


def _ass_ts(ts):
    """ASS 时间 H:MM:SS.cc → WebVTT H:MM:SS.mmm。"""
    m = re.match(r"(\d+):(\d{2}):(\d{2})\.(\d{2})", ts.strip())
    if not m:
        return ts.strip()
    h, mm, ss, cc = m.groups()
    return f"{int(h):02d}:{mm}:{ss}.{int(cc) * 10:03d}"


def srt_to_vtt(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"(\d{2}:\d{2}:\d{2}),(\d{3})", r"\1.\2", text)
    return "WEBVTT\n\n" + text.lstrip("\n")


def ass_to_vtt(text):
    cues = []
    for line in text.splitlines():
        if line.startswith("Dialogue:"):
            parts = line.split(",", 9)
            if len(parts) >= 10:
                start, end = _ass_ts(parts[1]), _ass_ts(parts[2])
                body = parts[9].replace("\\N", "\n").replace("\\n", "\n")
                body = re.sub(r"\{[^}]*\}", "", body).strip()
                if body:
                    cues.append(f"{start} --> {end}\n{body}")
    return "WEBVTT\n\n" + "\n\n".join(cues)


def to_vtt(raw, ext):
    if ext == ".vtt":
        return raw
    if ext in (".srt",):
        return srt_to_vtt(raw)
    if ext in (".ass", ".ssa"):
        return ass_to_vtt(raw)
    return None
