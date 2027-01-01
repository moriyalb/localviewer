# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

pairs = [
    # (规范目录, 资源名目录)
    (r"E:\系列电影\0_史诗\1985.Back.to.the.Future.回到未来\1985.Back.to.the.Future.回到未来",
     r"E:\系列电影\0_史诗\1985.Back.to.the.Future.回到未来\Back.to.the.Future.1985.1080p.BluRay.H264.AAC-RARBG"),
    (r"E:\系列电影\0_史诗\1985.Back.to.the.Future.回到未来\1989.Back.to.the.Future.Part.II.回到未来2",
     r"E:\系列电影\0_史诗\1985.Back.to.the.Future.回到未来\Back.To.The.Future.Part.II.1989.1080p.BluRay.H264.AAC-RARBG"),
    (r"E:\系列电影\0_史诗\1985.Back.to.the.Future.回到未来\1990.Back.to.the.Future.Part.III.回到未来3",
     r"E:\系列电影\0_史诗\1985.Back.to.the.Future.回到未来\Back.To.The.Future.Part.III.1990.1080p.BluRay.H264.AAC-RARBG"),
    (r"E:\系列电影\0_史诗\1995.Chinese.Odyssey.大话西游\1995.大话西游I.月光宝盒.A.Chinese.Odyssey.Part.One.Pandoras.Box",
     r"E:\系列电影\0_史诗\1995.Chinese.Odyssey.大话西游\A.Chinese.Odyssey.Part.One.Pandoras.Box.1995.1080p.BluRay.x264.DTS-FGT"),
    (r"E:\系列电影\0_史诗\1995.Chinese.Odyssey.大话西游\1995.大话西游II.仙履奇缘.A.Chinese.Odyssey.Part.Two.Cinderella",
     r"E:\系列电影\0_史诗\1995.Chinese.Odyssey.大话西游\A.Chinese.Odyssey.Part.Two.Cinderella.1994.1080p.BluRay.x264-Japhson"),
    (r"E:\系列电影\2_其他\1990.笑傲江湖.Swordsman\1990.笑傲江湖.Swordsman",
     r"E:\系列电影\2_其他\1990.笑傲江湖.Swordsman\Swordsman.1990.CHINESE.1080p.BluRay.H264.AAC-VXT"),
    (r"E:\系列电影\2_其他\1990.笑傲江湖.Swordsman\1992.笑傲江湖2.东方不败.Swordsman.2",
     r"E:\系列电影\2_其他\1990.笑傲江湖.Swordsman\Swordsman.II.1992.CHINESE.1080p.BluRay.H264.AAC-VXT"),
    (r"E:\系列电影\2_其他\1990.笑傲江湖.Swordsman\1993.笑傲江湖3.东方不败风云再起.Swordsman.3",
     r"E:\系列电影\2_其他\1990.笑傲江湖.Swordsman\Swordsman.III.The.East.Is.Red.1993.CHINESE.1080p.BluRay.H264.AAC-VXT"),
]

def vids(d):
    out = []
    if not os.path.isdir(d): return out
    for f in os.listdir(d):
        fp = os.path.join(d, f)
        if os.path.isfile(fp) and os.path.splitext(f)[1].lower() in core.VIDEO_EXT:
            out.append((f, os.path.getsize(fp)))
    return out

for a, b in pairs:
    va, vb = vids(a), vids(b)
    print("◆ 规范目录:", os.path.basename(a))
    for f, s in va: print(f"    A {s/1024/1024:8.1f}MB  {f}")
    print("  资源目录:", os.path.basename(b))
    for f, s in vb: print(f"    B {s/1024/1024:8.1f}MB  {f}")
    sa = sum(s for _, s in va); sb = sum(s for _, s in vb)
    print(f"  合计 A={sa/1024/1024:.1f}MB  B={sb/1024/1024:.1f}MB  {'大小接近' if abs(sa-sb) < 100*1024*1024 else '大小差异大'}")
    print()
