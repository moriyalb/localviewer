# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEFTOVER = [
 r"E:\系列电影\0_史诗\2019.流浪地球.The.Wandering.Earth\2019.The.Wandering.Earth.流浪地球\[TGx]Downloaded from torrentgalaxy.to .txt",
 r"E:\系列电影\0_史诗\2019.流浪地球.The.Wandering.Earth\2023.The.Wandering.Earth.II.流浪地球2\MediaInfo.txt",
 r"E:\系列电影\1_动画\2008.Kung.Fu.Panda.功夫熊猫系列\2016.Kung.Fu.Panda.3.功夫熊猫3\RARBG.txt",
 r"E:\系列电影\1_动画\2008.Kung.Fu.Panda.功夫熊猫系列\2016.Kung.Fu.Panda.3.功夫熊猫3\RARBG_DO_NOT_MIRROR.exe",
 r"E:\系列电影\1_动画\2008.Kung.Fu.Panda.功夫熊猫系列\2024.Kung.Fu.Panda.4.功夫熊猫4\www.YTS.MX.jpg",
 r"E:\系列电影\1_动画\2008.Kung.Fu.Panda.功夫熊猫系列\2024.Kung.Fu.Panda.4.功夫熊猫4\YIFYStatus.com.txt",
 r"E:\系列电影\2_其他\2013.The.Conjuring.招魂\2016.The.Conjuring.2.招魂2\RARBG.txt",
 r"E:\系列电影\2_其他\2013.The.Conjuring.招魂\2016.The.Conjuring.2.招魂2\RARBG_DO_NOT_MIRROR.exe",
 r"E:\系列电影\2_其他\2013.The.Conjuring.招魂\2021.The.Conjuring.The.Devil.Made.Me.Do.It.招魂3\RARBG.txt",
 r"E:\系列电影\2_其他\2013.The.Conjuring.招魂\2021.The.Conjuring.The.Devil.Made.Me.Do.It.招魂3\RARBG_DO_NOT_MIRROR.exe",
]
if "--apply" in sys.argv:
    for p in LEFTOVER:
        if os.path.isfile(p):
            os.remove(p); print("已删:", os.path.basename(p))
        else:
            print("不存在:", p)
else:
    for p in LEFTOVER:
        print(("存在 " if os.path.isfile(p) else "缺失 "), p)
