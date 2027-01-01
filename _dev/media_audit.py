# -*- coding: utf-8 -*-
import os, sys, json, collections, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

conn = core.get_conn()
rows = conn.execute("SELECT folder, videos FROM movies WHERE is_tv=0").fetchall()
conn.close()

ext = collections.Counter()
codec = collections.Counter()
SUB_EXT = {".srt", ".ass", ".ssa", ".sub", ".idx", ".vtt"}
sub_ext = collections.Counter()
sub_per_folder = 0
video_n = 0
compat_mp4_h264 = 0  # 粗判移动可原生直链

for r in rows:
    vids = json.loads(r["videos"] or "[]")
    has_sub = False
    for v in vids:
        video_n += 1
        e = os.path.splitext(v)[1].lower()
        ext[e] += 1
        low = v.lower()
        for tag in ("x264", "h264", "x265", "h265", "hevc", "av1", "vp9", "remux", "dts", "aac", "ac3", "rmvb"):
            if tag in low:
                codec[tag] += 1
        # 粗判：mp4 且 h264/aac → 移动原生友好
        if e == ".mp4" and ("x264" in low or "h264" in low):
            compat_mp4_h264 += 1
    # 磁盘扫字幕（仅当前 folder）
    if os.path.isdir(r["folder"]):
        try:
            for dp, _, fns in os.walk(r["folder"]):
                for f in fns:
                    se = os.path.splitext(f)[1].lower()
                    if se in SUB_EXT:
                        sub_ext[se] += 1
                        has_sub = True
        except OSError:
            pass
    if has_sub:
        sub_per_folder += 1

print(f"影片目录 {len(rows)}，视频文件 {video_n}")
print("\n== 视频容器扩展名 ==")
for k, n in ext.most_common():
    print(f"  {k or '(无扩展名)':10} {n}")
print("\n== 编码/封装关键词（文件名命中，可叠加） ==")
for k, n in codec.most_common():
    print(f"  {k:8} {n}")
print(f"\n粗判 MP4+H.264 移动原生友好: {compat_mp4_h264} / {video_n}")
print("\n== 字幕扩展名 ==")
for k, n in sub_ext.most_common():
    print(f"  {k:6} {n}")
print(f"含字幕的目录: {sub_per_folder}")
