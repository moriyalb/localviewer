# -*- coding: utf-8 -*-
"""去重删除：按用户决策删除重复的一侧。
默认 dry-run（只校验+出清单，不删任何东西）；加 --apply 才真正递归删除。
安全校验：
  1) 待删目录存在、含至少 1 个视频；
  2) 保留侧目录存在、含至少 1 个视频（防止删掉唯一一份）；
  3) 待删 != 保留；待删路径不得是扫描根目录或系列父容器；
  4) 逐条列出目录内全部文件（视频/字幕/其他）与总大小。
"""
import os, sys, shutil, json, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core

APPLY = "--apply" in sys.argv
OUT_MD = r"E:\系列电影\去重删除清单.md"

# (片名, 待删目录, 保留侧目录, 决策备注)
PLAN = [
    # —— 同版副本：删 E 盘 12 部（保留 Y）——
    ("1994 阿甘正传", r"E:\电影\1995\1994.Forrest.Gump.阿甘正传",
     r"Y:\电影\1995\1994.Forrest.Gump.阿甘正传", "同版副本，删E"),
    ("2000 卧虎藏龙", r"E:\系列电影\2_其他\2000.卧虎藏龙.Crouching.Tiger.Hidden.Dragon",
     r"Y:\电影\0_系列待整理\2000.Crouching.Tiger.Hidden.Dragon.卧虎藏龙", "同版副本，删E"),
    ("2001 天使爱美丽", r"E:\电影\2005\2001.Le.Fabuleux.Destin.d.Amelie.Poulain.天使爱美丽",
     r"Y:\电影\2005\2001.Le.Fabuleux.Destin.d.Amelie.Poulain.天使爱美丽", "同版副本，删E"),
    ("2004 暖暖内含光", r"E:\电影\2005\2004.Eternal.Sunshine.Of.The.Spotless.Mind.暖暖内含光",
     r"Y:\电影\2005\2004.Eternal.Sunshine.Of.The.Spotless.Mind.暖暖内含光", "同版副本，删E"),
    ("2010 盗梦空间", r"E:\电影\2010\2010.Inception.盗梦空间",
     r"Y:\电影\2010\2010.Inception.盗梦空间", "同版副本，删E"),
    ("2013 华尔街之狼", r"E:\电影\2015\2013.The.Wolf.of.Wall.Street.华尔街之狼",
     r"Y:\电影\2015\2013.The.Wolf.of.Wall.Street.华尔街之狼", "同版副本，删E"),
    ("2014 星际穿越", r"E:\电影\2015\2014.Interstellar.星际穿越",
     r"Y:\电影\2015\2014.Interstellar.星际穿越", "同版副本，删E"),
    ("2016 不成问题的问题", r"E:\电影\2016\2016.不成问题的问题.Mr. No.Problem",
     r"Y:\电影\2016\2016.Mr.No.Problem.不成问题的问题", "同版副本，删E"),
    ("2016 斯隆女士", r"E:\电影\2016\2016.Miss.Sloane.斯隆女士",
     r"Y:\电影\2016\2016.Miss.Sloane.斯隆女士", "同版副本，删E"),
    ("2018 一出好戏", r"E:\电影\2018\2018.一出好戏.The.Island",
     r"Y:\电影\2018\2018.The.Island.一出好戏", "同版副本，删E"),
    ("2018 无名之辈", r"E:\电影\2018\2018.无名之辈.A.Cool.Fish",
     r"Y:\电影\2018\2018.A.Cool.Fish.无名之辈", "同版副本，删E"),
    ("2018 波西米亚狂想曲", r"E:\电影\2018\2018.Bohemian.Rhapsody.波西米亚狂想曲",
     r"Y:\电影\2018\2018.Bohemian.Rhapsody.波西米亚狂想曲", "同版副本，删E"),

    # —— 同版副本：2 部动画保留 E，删 Y ——
    ("2015 头脑特工队(动画)", r"Y:\电影\0_系列待整理\2015.Inside.Out.头脑特工队",
     r"E:\系列电影\1_动画\2015.Inside.Out.头脑特工队系列\2015.Inside.Out.头脑特工队", "动画，保留E，删Y"),
    ("2019 变身特工(动画)", r"Y:\电影\2019\2019.Spies.in.Disguise.变身特工",
     r"E:\系列电影\1_动画\0_独立动画片\2019.Spies.in.Disguise.变身特工", "动画，保留E，删Y"),

    # —— 异版：删 E 低配 12 部（保留 Y 高清）——
    ("1995 极度恐慌", r"E:\电影\1995\1995.Outbreak.极度恐慌",
     r"Y:\电影\1995\1995.Outbreak.极度恐慌", "异版，删E低配"),
    ("1997 侏罗纪公园2", r"E:\系列电影\0_史诗\1993.Jurassic.Park.侏罗纪公园\1997.Jurassic.Park.The.Lost.World.侏罗纪公园2.失落的世界",
     r"Y:\电影\0_系列待整理\1997.Jurassic.Park.II.The.Lost.World.侏罗纪公园2失落的世界", "异版，删E低配"),
    ("1998 两杆大烟枪", r"E:\电影\2000\1998.Lock.Stock.and.Two.Smoking.Barrels.两杆大烟枪",
     r"Y:\电影\2000\1998.Lock.Stock.and.Two.Smoking.Barrels.两杆大烟枪", "异版，删E低配"),
    ("1999 美国派", r"E:\系列电影\0_史诗\1999.American.Pie.美国派\1999.Ameracan.Pie.美国派",
     r"Y:\电影\0_系列待整理\1999.American.Pie.美国派", "异版，删E低配"),
    ("2000 记忆碎片", r"E:\电影\2000\2000.Memento.记忆碎片",
     r"Y:\电影\2000\2000.Memento.记忆碎片", "异版，删E低配"),
    ("2001 小岛惊魂", r"E:\电影\2005\2001.The.Others.小岛惊魂",
     r"Y:\电影\2005\2001.The.Others.小岛惊魂", "异版，删E低配"),
    ("2001 怪兽电力公司", r"E:\系列电影\1_动画\2001.Monsters.Inc.怪兽电力公司系列\2001.Monsters.Inc.怪兽电力公司",
     r"Y:\电影\0_系列待整理\2001.Monsters.Inc.怪兽电力公司", "异版，删E低配"),
    ("2001 穆赫兰道", r"E:\电影\2005\2001.Mulholland.Drive.穆赫兰道",
     r"Y:\电影\2005\2001.Mulholland.Dr.穆赫兰道", "异版，删E低配"),
    ("2002 少数派报告", r"E:\电影\2005\2002.Minority.Report.少数派报告",
     r"Y:\电影\2005\2002.Minority.Report.少数派报告", "异版，删E低配"),
    ("2002 星银岛", r"E:\系列电影\1_动画\0_独立动画片\2002.Treasure.Planet.星银岛",
     r"Y:\电影\2005\2002.Treasure.Planet.星银岛", "异版，删E低配"),
    ("2002 猫鼠游戏", r"E:\电影\2005\2002.Catch.Me.If.You.Can.猫鼠游戏",
     r"Y:\电影\2005\2002.Catch.Me.If.You.Can.猫鼠游戏", "异版，删E低配"),
    ("2009 阿凡达", r"E:\系列电影\2_其他\2009.Avatar.阿凡达\2009.Avatar.阿凡达",
     r"Y:\电影\0_系列待整理\2009.Avatar.阿凡达", "异版，删E低配"),

    # —— 同盘重复 ——
    ("1997 第五元素(H264)", r"Y:\电影\0_系列待整理\1997.The.Fifth.Element.第五元素",
     r"Y:\电影\0_系列待整理\1997.The.Fifth.Element.第五元素.2", "同盘，删H264留x265"),
    ("2019 流浪地球(WEB-DL)", r"E:\电影\2019\2019.The.Wandering.Earth.流浪地球",
     r"E:\系列电影\0_史诗\2019.流浪地球.The.Wandering.Earth\2019.The.Wandering.Earth.流浪地球", "同盘，删WEB-DL留DTS版"),
]

SUB_EXT = {".srt", ".ass", ".ssa", ".sub", ".idx", ".vtt"}
PROTECTED = set(core.GROUP_CONTAINERS)


def cleanup_empty_parents(deleted, roots):
    """删除内层后逐级向上：父目录仅当确实为空才删；非空或受保护则停止。返回删掉的空目录。"""
    removed = []
    root_norm = [os.path.normpath(r) for r in roots]
    p = os.path.dirname(deleted)
    while p and os.path.isdir(p):
        if os.path.normpath(p) in root_norm:
            break
        if os.path.basename(p) in PROTECTED:
            break
        try:
            if os.listdir(p):  # 非空，停止
                break
            os.rmdir(p)
            removed.append(p)
        except OSError:
            break
        p = os.path.dirname(p)
    return removed


def scan_dir(d):
    """返回 (视频列表, 字幕列表, 其他文件列表, 总字节)。"""
    vids, subs, others, total = [], [], [], 0
    if not os.path.isdir(d):
        return vids, subs, others, total
    for dp, _, fns in os.walk(d):
        for f in fns:
            fp = os.path.join(dp, f)
            try:
                sz = os.path.getsize(fp)
            except OSError:
                sz = 0
            total += sz
            ext = os.path.splitext(f)[1].lower()
            rel = os.path.relpath(fp, d)
            if ext in core.VIDEO_EXT:
                vids.append((rel, sz))
            elif ext in SUB_EXT:
                subs.append((rel, sz))
            else:
                others.append((rel, sz))
    return vids, subs, others, total


def mb(n):
    return n / 1024 / 1024


def main():
    rows = []
    problems = []
    roots = [os.path.normpath(r) for r in core.CFG["roots"]]

    for title, dele, keep, note in PLAN:
        dele_n, keep_n = os.path.normpath(dele), os.path.normpath(keep)
        vids, subs, others, total = scan_dir(dele_n)
        kv, ks, ko, ktotal = scan_dir(keep_n)

        errs = []
        if dele_n == keep_n:
            errs.append("待删与保留路径相同")
        if dele_n in roots:
            errs.append("待删路径是扫描根目录，禁止")
        if not os.path.isdir(dele_n):
            errs.append("待删目录不存在")
        elif not vids:
            errs.append("待删目录内无视频文件")
        if not os.path.isdir(keep_n):
            errs.append("保留侧目录不存在")
        elif not kv:
            errs.append("保留侧目录内无视频文件（禁止删唯一一份）")

        status = "OK" if not errs else "校验失败"
        if errs:
            problems.append((title, dele_n, errs))

        rows.append({
            "title": title, "note": note, "dele": dele_n, "keep": keep_n,
            "vids": vids, "subs": subs, "others": others, "total": total,
            "keep_vids": kv, "keep_total": ktotal, "errs": errs, "status": status,
        })

    # 控制台输出
    print(f"计划删除 {len(rows)} 个目录；校验失败 {len(problems)} 个；模式={'APPLY' if APPLY else 'DRY-RUN'}\n")
    freespace = 0
    for r in rows:
        freespace += r["total"]
        print(f"[{r['status']}] {r['title']}  {mb(r['total']):.0f}MB  ({r['note']})")
        print(f"    删: {r['dele']}")
        for v, s in r["vids"]:
            print(f"      视频 {mb(s):.0f}MB  {v}")
        for s, _ in r["subs"]:
            print(f"      字幕 {s}")
        for o, _ in r["others"]:
            print(f"      其他 {o}")
        print(f"    留: {r['keep']}  视频{len(r['keep_vids'])}个 {mb(r['keep_total']):.0f}MB")
        if r["errs"]:
            for e in r["errs"]:
                print(f"      !! {e}")
        print()

    print(f"预计释放（待删侧合计）: {mb(freespace):.1f} MB")

    # 生成清单 MD
    lines = ["# 去重删除清单（dry-run 校验）", "",
             f"- 模式：**{'APPLY 已执行删除' if APPLY else 'DRY-RUN 未删除任何文件'}**",
             f"- 计划删除目录：{len(rows)} 个；校验失败：{len(problems)} 个",
             f"- 预计释放空间：{mb(freespace):.1f} MB", ""]
    for r in rows:
        lines.append(f"## [{r['status']}] {r['title']}　（{r['note']}，{mb(r['total']):.0f}MB）")
        lines.append(f"- **删除**：`{r['dele']}`")
        for v, s in r["vids"]:
            lines.append(f"  - 视频 {mb(s):.0f}MB：{v}")
        for s, _ in r["subs"]:
            lines.append(f"  - 字幕：{s}")
        for o, _ in r["others"]:
            lines.append(f"  - 其他：{o}")
        lines.append(f"- **保留**：`{r['keep']}`（视频 {len(r['keep_vids'])} 个，{mb(r['keep_total']):.0f}MB）")
        if r["errs"]:
            lines.append(f"- ⚠️ 校验问题：{'；'.join(r['errs'])}")
        lines.append("")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("清单:", OUT_MD)

    if problems:
        print("\n存在校验失败条目，禁止 APPLY。请先核对上面的 !! 项。")
        sys.exit(2)

    if not APPLY:
        print("\nDRY-RUN 完成。确认清单无误后，加 --apply 执行删除。")
        return

    # ---- 真正删除 ----
    print("\n开始删除...")
    freed = 0
    removed_parents = []
    for r in rows:
        if r["errs"]:
            continue
        try:
            shutil.rmtree(r["dele"])
            freed += r["total"]
            print(f"已删 {mb(r['total']):.0f}MB  {r['title']}")
            for pp in cleanup_empty_parents(r["dele"], core.CFG["roots"]):
                removed_parents.append(pp)
                print(f"  清理空父目录: {pp}")
        except Exception as e:
            print(f"删除失败 {r['title']}: {e}")
    print(f"\n完成，释放约 {mb(freed):.1f} MB；清理空父目录 {len(removed_parents)} 个")
    for pp in removed_parents:
        print(f"  - {pp}")


if __name__ == "__main__":
    main()
