# -*- coding: utf-8 -*-
"""目录扫描：流式单遍 DFS，边遍历边写库，定期提交并打印进度（适配慢速盘）。"""
import os, json, sys, core

_progress = {"n": 0}


def _list_dir(p):
    try:
        return os.listdir(p)
    except (OSError, PermissionError):
        return []


def scan(roots=None, clear=True, verbose=True):
    if roots is None:
        roots = core.CFG["roots"]
    conn = core.get_conn()
    if clear:
        conn.execute("DELETE FROM movies")
        conn.commit()

    for root in roots:
        if not os.path.isdir(root):
            if verbose:
                print(f"跳过(不存在): {root}", flush=True)
            continue
        before = conn.execute("SELECT COUNT(*) c FROM movies").fetchone()["c"]
        _walk(root, root, "", "", conn)
        conn.commit()
        after = conn.execute("SELECT COUNT(*) c FROM movies").fetchone()["c"]
        if verbose:
            print(f"完成: {root}  新增 {after-before} 条", flush=True)

    total = conn.execute("SELECT COUNT(*) c FROM movies").fetchone()["c"]
    todo = conn.execute("SELECT COUNT(*) c FROM movies WHERE is_todo=1").fetchone()["c"]
    conn.close()
    return total, todo


def _walk(dir_path, root, series, group, conn):
    name = os.path.basename(dir_path)
    entries = _list_dir(dir_path)
    files, dirs = [], []
    for e in entries:
        full = os.path.join(dir_path, e)
        try:
            is_dir = os.path.isdir(full)
        except OSError:
            continue
        if is_dir:
            if e.lower() not in core.SKIP_DIRS:
                dirs.append(e)
        else:
            files.append(e)

    vids = [f for f in files if os.path.splitext(f)[1].lower() in core.VIDEO_EXT]
    new_series = name if "系列" in name else series
    new_group = name if name in core.GROUP_CONTAINERS else group
    parsed = core.parse_folder(name)
    is_container = bool(core.YEAR_RE.fullmatch(name)) or name in core.GROUP_CONTAINERS

    def add(folder, title_cn, title_en, year, is_todo, is_tv, videos, parent):
        conn.execute(
            """INSERT OR IGNORE INTO movies
               (folder, parent, source_root, rel_path, title_cn, title_en, year,
                is_todo, is_tv, videos, scanned_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (folder, parent, root, "", title_cn, title_en, year, is_todo, is_tv,
             json.dumps(videos, ensure_ascii=False), core.now_str()))
        _progress["n"] += 1
        if _progress["n"] % 25 == 0:
            conn.commit()
            print(f"  ...已入库 {_progress['n']}", flush=True)

    if is_container:
        for v in vids:
            fp = core.parse_folder(os.path.splitext(v)[0])
            add(dir_path, fp["title_cn"], fp["title_en"], fp["year"] or parsed["year"],
                0, 0, [v], new_series or new_group or "")
    elif vids:
        is_tv = core.is_tv_folder(vids, name, dir_path)
        if not is_tv:  # 剧集暂不纳入电影库，后续单独处理
            add(dir_path, parsed["title_cn"], parsed["title_en"], parsed["year"],
                1 if parsed["is_todo"] else 0, 0, vids,
                new_series or new_group or "")
    elif parsed["is_todo"]:
        add(dir_path, parsed["title_cn"], parsed["title_en"], parsed["year"],
            1, 0, [], new_series or new_group or "")

    for d in dirs:
        _walk(os.path.join(dir_path, d), root, new_series, new_group, conn)


if __name__ == "__main__":
    core.init_db()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    append = "--append" in sys.argv
    roots = args if args else None
    t, td = scan(roots, clear=not append)
    print(f"扫描完成：条目 {t}，待下载预留 {td}", flush=True)
