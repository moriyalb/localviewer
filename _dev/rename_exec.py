# -*- coding: utf-8 -*-
"""重命名待规范目录（无冲突组）。dry-run 先检查，--apply 执行。"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# (旧目录名, 父目录, 新目录名)
RENAME = [
    # 星际旅行系列
    ("Star.Trek.The.Motion.Picture.1979.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1979.Star.Trek.The.Motion.Picture.星际旅行1.无限太空"),
    ("Star.Trek.II.The.Wrath.of.Khan.1982.DC.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1982.Star.Trek.II.The.Wrath.of.Khan.星际旅行2.可汗怒吼"),
    ("Star.Trek.III.The.Search.For.Spock.1984.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1984.Star.Trek.III.The.Search.For.Spock.星际旅行3.石破天惊"),
    ("Star.Trek.IV.The.Voyage.Home.1986.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1986.Star.Trek.IV.The.Voyage.Home.星际旅行4.抢救未来"),
    ("Star.Trek.V.The.Final.Frontier.1989.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1989.Star.Trek.V.The.Final.Frontier.星际旅行5.终极先锋"),
    ("Star.Trek.VI.The.Undiscovered.Country.1991.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1991.Star.Trek.VI.The.Undiscovered.Country.星际旅行6.未来之城"),
    ("Star.Trek.Generations.1994.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1994.Star.Trek.Generations.星际旅行7.斗转星移"),
    ("Star.Trek.First.Contact.1996.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1996.Star.Trek.First.Contact.星际旅行8.第一类接触"),
    ("Star.Trek.Insurrection.1998.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "1998.Star.Trek.Insurrection.星际旅行9.起义"),
    ("Star.Trek.Nemesis.2002.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "2002.Star.Trek.Nemesis.星际旅行10.复仇女神"),
    ("Star.Trek.2009.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "2009.Star.Trek.星际迷航"),
    ("Star.Trek.Into.Darkness.2013.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "2013.Star.Trek.Into.Darkness.星际迷航2.暗黑无界"),
    ("Star.Trek.Beyond.2016.1080p.BluRay.H264.AAC-RARBG",
     r"E:\系列电影\1979.Star.Trek.星际旅行系列", "2016.Star.Trek.Beyond.星际迷航3.超越星辰"),
    # 流浪地球
    ("The.Wandering.Earth.2019.CHINESE.1080p.BluRay.x264.DTS-FGT[TGx]",
     r"E:\系列电影\0_史诗\2019.流浪地球.The.Wandering.Earth", "2019.The.Wandering.Earth.流浪地球"),
    ("The.Wandering.Earth.II.2023.1080p.BDRemux.Chi.Eng.X264_ztorrenter",
     r"E:\系列电影\0_史诗\2019.流浪地球.The.Wandering.Earth", "2023.The.Wandering.Earth.II.流浪地球2"),
    # 功夫熊猫
    ("Kung.Fu.Panda.3.2016.1080p.BluRay.x265-RARBG",
     r"E:\系列电影\1_动画\2008.Kung.Fu.Panda.功夫熊猫系列", "2016.Kung.Fu.Panda.3.功夫熊猫3"),
    ("Kung Fu Panda 4 (2024) [1080p] [WEBRip] [5.1] [YTS.MX]",
     r"E:\系列电影\1_动画\2008.Kung.Fu.Panda.功夫熊猫系列", "2024.Kung.Fu.Panda.4.功夫熊猫4"),
    # 小黄人
    ("Minions.The.Rise.of.Gru.2022.1080p.WEBRip.x264-RARBG",
     r"E:\系列电影\1_动画\2010.Despicable.Me.小黄人系列", "2022.Minions.The.Rise.of.Gru.小黄人大眼萌2"),
    # 招魂
    ("The.Conjuring.2.2016.1080p.BluRay.x265-RARBG",
     r"E:\系列电影\2_其他\2013.The.Conjuring.招魂", "2016.The.Conjuring.2.招魂2"),
    ("The.Conjuring.The.Devil.Made.Me.Do.It.2021.1080p.WEBRip.x264-RARBG",
     r"E:\系列电影\2_其他\2013.The.Conjuring.招魂", "2021.The.Conjuring.The.Devil.Made.Me.Do.It.招魂3"),
    # 惊天营救
    ("Extraction 2 (2023) [1080p] [WEBRip] [5.1] [YTS.MX]",
     r"E:\系列电影\2_其他\2020.Extraction.惊天营救", "2023.Extraction.2.惊天营救2"),
    # 独立片
    ("2006.疯狂的石头", r"E:\电影\2010", "2006.Crazy.Stone.疯狂的石头"),
]

def check():
    ok = True
    for old, parent, new in RENAME:
        op = os.path.join(parent, old)
        np = os.path.join(parent, new)
        oex = os.path.isdir(op)
        nex = os.path.exists(np)
        flag = "OK" if oex and not nex else "!!"
        if not oex or nex: ok = False
        print(f"[{flag}] {old}\n      -> {new}  (源{'有' if oex else '缺失'} 目标{'已存在!' if nex else '空闲'})")
    print("\n=== 可执行 ===" if ok else "\n=== 有冲突/缺失, 暂停 ===")
    return ok

def apply():
    for old, parent, new in RENAME:
        op = os.path.join(parent, old)
        np = os.path.join(parent, new)
        os.rename(op, np)
        print(f"[改名] {new}")
    print("=== 重命名完成 ===")

if __name__ == "__main__":
    if "--apply" in sys.argv:
        apply()
    else:
        check()
