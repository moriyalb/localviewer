# -*- coding: utf-8 -*-
import os

TARGETS = [
    r"E:\电影\2026\2026.Project.Hail.Mary.挽救计划",
    r"E:\漫画宇宙电影\Marvel's Universe\M36.2026.Spider-Man.Brand.New.Day.蜘蛛侠.崭新之日",
    r"E:\系列电影\1_动画\0_独立动画片\2026.The.Cat.In.The.Hat.戴帽子的猫",
    r"E:\系列电影\1977.Star.Wars.星球大战系列\2026.The.Mandalorian.And.Grogu.星球大战.曼达洛人与古古",
    r"E:\电影\2026\2026.The.Odyssey.奥德赛",
    r"E:\漫画宇宙电影\DC's Movie\DC.x.2026.Batman.Knightfall.Part.2.Knightquest.蝙蝠侠.骑士陨落2.骑士远征",
    r"E:\电影\2026\2026.You.Can.See.Everything.一切如你所见",
    r"E:\系列电影\1_动画\1995.Toy.Story.玩具总动员系列\2026.Toy.Story.5.玩具总动员5",
]
VID = (".mp4", ".mkv", ".avi", ".mov", ".wmv", ".ts")
for t in TARGETS:
    if not os.path.isdir(t):
        print("!! 目标缺失:", t); continue
    vids, subs, other = [], [], []
    for root, _, files in os.walk(t):
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in VID: vids.append(f)
            elif ext in (".srt", ".ass", ".ssa"): subs.append(f)
            else: other.append(f)
    print(f"[OK] {os.path.basename(t)}")
    print(f"     视频 {len(vids)}  字幕 {len(subs)}  其他 {len(other)}")
    for v in vids: print("     🎬", v)

# 源目录残留
src = r"E:\迅雷下载\Movie"
left = os.listdir(src)
print("\n源目录剩余条目:", left if left else "（已清空）")
