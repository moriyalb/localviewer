# -*- coding: utf-8 -*-
import os, sys, shutil

SRC = r"E:\迅雷下载\Movie"

# 整目录迁移: (源目录名, 目标父目录, 目标目录名)
DIR_MOVES = [
    ("Project Hail Mary (2026) [IMAX] [1080p] [WEBRip] [5.1] [YTS.BZ]",
     r"E:\电影\2026", "2026.Project.Hail.Mary.挽救计划"),
    ("Spider-Man Brand New Day (2026) [1080p] [WEBRip] [5.1] [YTS.GG - YTS.BZ]",
     r"E:\漫画宇宙电影\Marvel's Universe", "M36.2026.Spider-Man.Brand.New.Day.蜘蛛侠.崭新之日"),
    ("The Cat In The Hat (2026) [1080p] [WEBRip] [5.1] [YTS.GG - YTS.BZ]",
     r"E:\系列电影\1_动画\0_独立动画片", "2026.The.Cat.In.The.Hat.戴帽子的猫"),
    ("The Mandalorian And Grogu (2026) [1080p] [WEBRip] [5.1] [YTS.GG - YTS.BZ]",
     r"E:\系列电影\1977.Star.Wars.星球大战系列", "2026.The.Mandalorian.And.Grogu.星球大战.曼达洛人与古古"),
    ("The Odyssey (2026) [1080p] [BluRay] [5.1] [YTS.GG - YTS.BZ]",
     r"E:\电影\2026", "2026.The.Odyssey.奥德赛"),
]

# 根目录裸文件: (文件名, 目标父目录, 目标目录名)
FILE_MOVES = [
    ("Batman.Knightfall.Part.2.Knightquest.2026.1080p.Bluray.10Bit.DDP5.1.x265-NeoNoir.mkv",
     r"E:\漫画宇宙电影\DC's Movie", "DC.x.2026.Batman.Knightfall.Part.2.Knightquest.蝙蝠侠.骑士陨落2.骑士远征"),
    ("You.Can.See.Everything.2026.1080p.WEBRip.10Bit.DDP5.1.x265-NeoNoir.mkv",
     r"E:\电影\2026", "2026.You.Can.See.Everything.一切如你所见"),
]

# Toy Story 5: 已有 TODO 占位
TOY_SRC = "Toy Story 5 (2026) [1080p] [WEBRip] [5.1] [YTS.GG - YTS.BZ]"
TOY_PARENT = r"E:\系列电影\1_动画\1995.Toy.Story.玩具总动员系列"
TOY_TODO = "TODO.待下载.2026.Toy.Story.5.玩具总动员5"
TOY_FINAL = "2026.Toy.Story.5.玩具总动员5"

def check():
    ok = True
    for s, parent, name in DIR_MOVES:
        sp = os.path.join(SRC, s)
        tp = os.path.join(parent, name)
        sex = os.path.isdir(sp)
        tex = os.path.exists(tp)
        print(f"[DIR] src={'OK' if sex else '缺失!!'}  target={'已存在!!' if tex else '空闲'}")
        print(f"   {s}\n   -> {tp}\n")
        if not sex or tex: ok = False
    for f, parent, name in FILE_MOVES:
        fp = os.path.join(SRC, f)
        tp = os.path.join(parent, name)
        fex = os.path.isfile(fp)
        tex = os.path.exists(tp)
        print(f"[FILE] src={'OK' if fex else '缺失!!'}  target={'已存在!!' if tex else '空闲'}")
        print(f"   {f}\n   -> {tp}\n")
        if not fex or tex: ok = False
    # toy
    tsp = os.path.join(SRC, TOY_SRC)
    ttodo = os.path.join(TOY_PARENT, TOY_TODO)
    tfin = os.path.join(TOY_PARENT, TOY_FINAL)
    print(f"[TOY] src={'OK' if os.path.isdir(tsp) else '缺失!!'}  TODO占位={'有' if os.path.isdir(ttodo) else '无!!'}  正式名={'已存在!!' if os.path.exists(tfin) else '空闲'}")
    print(f"   {TOY_SRC}\n   -> {ttodo}  (改名 {TOY_FINAL})\n")
    if not os.path.isdir(tsp) or not os.path.isdir(ttodo) or os.path.exists(tfin): ok = False
    print("=== 检查通过, 可执行 ===" if ok else "=== 存在冲突/缺失, 先别执行 ===")

def apply():
    # 1) 整目录迁移
    for s, parent, name in DIR_MOVES:
        sp = os.path.join(SRC, s)
        os.makedirs(parent, exist_ok=True)
        tp = os.path.join(parent, name)
        print(f"[DIR] {os.path.basename(tp)}")
        shutil.move(sp, tp)
        print(f"   moved -> {tp}")
    # 2) 裸文件迁入新建目录
    for f, parent, name in FILE_MOVES:
        fp = os.path.join(SRC, f)
        tp = os.path.join(parent, name)
        os.makedirs(tp, exist_ok=True)
        print(f"[FILE] {name}")
        shutil.move(fp, os.path.join(tp, f))
        print(f"   moved -> {tp}")
    # 3) Toy Story 5: 文件并入已有 TODO 占位, 再去 TODO 前缀改名
    tsp = os.path.join(SRC, TOY_SRC)
    ttodo = os.path.join(TOY_PARENT, TOY_TODO)
    tfin = os.path.join(TOY_PARENT, TOY_FINAL)
    for entry in os.listdir(tsp):
        shutil.move(os.path.join(tsp, entry), os.path.join(ttodo, entry))
    os.rmdir(tsp)
    os.rename(ttodo, tfin)
    print(f"[TOY] {TOY_FINAL}  (并入占位并改名)")
    print("=== 迁移完成 ===")

if __name__ == "__main__":
    if "--apply" in sys.argv:
        apply()
    else:
        check()
