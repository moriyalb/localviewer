# -*- coding: utf-8 -*-
"""Flask 本地服务：浏览 / 筛选 / 详情 / 调起 PotPlayer / 图片代理。"""
import os, re, json, subprocess, threading, webbrowser, time, datetime, traceback, sys, requests, core, scanner, tmdb, player, transcode
from flask import Flask, request, jsonify, render_template, abort, send_file, Response

app = Flask(__name__, template_folder="templates")

# pythonw 无控制台时 stdout/stderr 为 None，重定向到日志文件，避免裸 print 崩溃
if sys.stdout is None:
    _log = open(os.path.join(core.BASE_DIR, "data", "service.log"), "a", encoding="utf-8")
    sys.stdout = _log
    sys.stderr = _log
POTPLAYER = core.CFG.get("potplayer", "")

# 海报本地磁盘缓存：命中后不再走代理重复下载
POSTER_DIR = os.path.join(core.BASE_DIR, "data", "posters")
os.makedirs(POSTER_DIR, exist_ok=True)

# 后台缓存进度状态
cache_state = {"running": False, "last": "", "last_at": "", "total": 0, "cached": 0, "pending": 0}

# 正在异步补全的目录（避免同一部重复起线程）
_pending_lookup = set()
_pending_lock = threading.Lock()


def _async_lookup(folder, title_cn, title_en, year):
    """后台线程异步补 TMDB 缓存；接口本身不等待网络。"""
    with _pending_lock:
        if folder in _pending_lookup:
            return
        _pending_lookup.add(folder)

    def _job():
        try:
            tmdb.lookup(folder, title_cn, title_en, year)
        except Exception:
            pass
        finally:
            with _pending_lock:
                _pending_lookup.discard(folder)

    threading.Thread(target=_job, daemon=True).start()

# 来源分组：系列电影下的动画单独拆出
ANIM_PREFIX = r"E:\系列电影\1_动画"
SOURCE_LABELS = {
    r"E:\电影": "E盘电影",
    r"E:\系列电影": "E盘系列电影",
    r"E:\漫画宇宙电影": "漫画宇宙",
    r"Y:\电影": "Y盘电影",
    "系列动画": "系列动画",
}


def _sg_sql(alias="m"):
    pref = f"{alias}." if alias else ""
    return (f"CASE WHEN {pref}folder LIKE 'E:\\系列电影\\1_动画%' "
            f"THEN '系列动画' ELSE {pref}source_root END")


def _row_to_dict(r):
    d = dict(r)
    d["videos"] = json.loads(d.get("videos") or "[]")
    return d


def _list_meta(conn, folders):
    if not folders:
        return {}
    q = ",".join("?" * len(folders))
    rows = conn.execute(f"SELECT * FROM meta WHERE folder IN ({q})", folders).fetchall()
    return {r["folder"]: dict(r) for r in rows}


def _cooled_down(updated_at):
    """未匹配条目是否过了重试冷却期。"""
    if not updated_at:
        return True
    try:
        t = datetime.datetime.strptime(updated_at, "%Y-%m-%d %H:%M:%S")
        minutes = core.CFG.get("cache_retry_cooldown_min", 60)
        return (datetime.datetime.now() - t).total_seconds() > minutes * 60
    except Exception:
        return True


def _pick_pending(conn):
    """挑一部待缓存影片：有视频优先，未匹配条目需过冷却期。"""
    rows = conn.execute(
        """SELECT m.id, m.folder, m.title_cn, m.title_en, m.year,
                  mt.matched AS mt_matched, mt.updated_at AS mt_at
           FROM movies m LEFT JOIN meta mt ON m.folder=mt.folder
           WHERE m.is_tv=0 AND (mt.folder IS NULL OR mt.matched=0)
           ORDER BY m.is_todo ASC, COALESCE(m.year,0) ASC""").fetchall()
    for r in rows:
        if r["mt_matched"] == 0 and not _cooled_down(r["mt_at"]):
            continue
        return r
    return None


def _cache_worker():
    """后台慢慢缓存：每间隔一部，直到没有待缓存条目。"""
    interval = float(core.CFG.get("cache_interval_sec", 10))
    cache_state["running"] = True
    while True:
        try:
            conn = core.get_conn()
            row = _pick_pending(conn)
            conn.close()
            if row:
                tmdb.lookup(row["folder"], row["title_cn"], row["title_en"], row["year"])
                cache_state["last"] = row["title_cn"]
                cache_state["last_at"] = core.now_str()
        except Exception as e:
            cache_state["last"] = f"[出错] {type(e).__name__}"
        try:
            conn = core.get_conn()
            cache_state["total"] = conn.execute("SELECT COUNT(*) c FROM movies WHERE is_tv=0").fetchone()["c"]
            cache_state["cached"] = conn.execute("SELECT COUNT(*) c FROM meta WHERE matched=1").fetchone()["c"]
            cache_state["pending"] = max(0, cache_state["total"] - cache_state["cached"])
            conn.close()
        except Exception:
            pass
        time.sleep(interval)


def _diag_dump():
    """定时把各 Python 线程栈落盘，卡死时直接读 data/diag.txt 定位。"""
    diag_path = os.path.join(core.BASE_DIR, "data", "diag.txt")
    while True:
        time.sleep(15)
        try:
            frames = sys._current_frames()
            with open(diag_path, "w", encoding="utf-8") as f:
                f.write(f"time={core.now_str()}\n")
                for th in threading.enumerate():
                    f.write(f"\n### {th.name} alive={th.is_alive()}\n")
                    f.write("".join(traceback.format_stack(frames.get(th.ident))))
        except Exception:
            pass


def _transcode_sweeper():
    """周期回收空闲超时的 HLS 转码任务。"""
    while True:
        time.sleep(60)
        try:
            transcode.sweep()
        except Exception:
            pass


@app.route("/api/diag/threads")
def diag_threads():
    frames = sys._current_frames()
    out = []
    for th in threading.enumerate():
        tb = "".join(traceback.format_stack(frames.get(th.ident)))
        out.append({"thread": th.name, "alive": th.is_alive(), "stack": tb[-1200:]})
    return jsonify(out)


@app.route("/api/cache/status")
def cache_status():
    return jsonify(cache_state)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/refresh")
def refresh():
    total, todo = scanner.scan()
    return jsonify({"ok": True, "total": total, "todo": todo})


@app.route("/api/options")
def options():
    conn = core.get_conn()
    years = [r["year"] for r in conn.execute("SELECT DISTINCT year FROM movies WHERE is_tv=0 AND year IS NOT NULL ORDER BY year")]
    series = [r["parent"] for r in conn.execute("SELECT DISTINCT parent FROM movies WHERE is_tv=0 AND parent<>'' ORDER BY parent")]
    src_rows = conn.execute(f"SELECT DISTINCT {_sg_sql('')} AS sg FROM movies WHERE is_tv=0 ORDER BY sg").fetchall()
    sources = [{"key": r["sg"], "label": SOURCE_LABELS.get(r["sg"], r["sg"])} for r in src_rows]
    genres = set()
    for r in conn.execute("SELECT genres FROM meta WHERE matched=1"):
        for g in json.loads(r["genres"] or "[]"):
            genres.add(g)
    conn.close()
    return jsonify({"years": years, "series": series, "sources": sources, "genres": sorted(genres)})


@app.route("/api/movies")
def movies():
    q = (request.args.get("q") or "").strip()
    year = request.args.get("year")
    genre = (request.args.get("genre") or "").strip()
    series = (request.args.get("series") or "").strip()
    source = (request.args.get("source") or "").strip()
    todo = request.args.get("todo", "all")
    matched = request.args.get("matched", "")

    conn = core.get_conn()
    sql = ("SELECT m.*, " + _sg_sql() + " AS source_group, "
           "mt.title AS mt_title, mt.poster, mt.rating, mt.genres, mt.matched AS mt_matched "
           "FROM movies m LEFT JOIN meta mt ON m.folder=mt.folder WHERE m.is_tv=0")
    args = []
    if q:
        sql += " AND (m.title_cn LIKE ? OR m.title_en LIKE ? OR m.parent LIKE ?)"
        like = f"%{q}%"
        args += [like, like, like]
    if year:
        sql += " AND m.year=?"
        args.append(int(year))
    if series:
        sql += " AND m.parent=?"
        args.append(series)
    if source:
        sql += f" AND {_sg_sql()}=?"
        args.append(source)
    if genre:
        sql += " AND mt.genres LIKE ?"
        args.append(f"%{genre}%")
    if todo == "1":
        sql += " AND m.is_todo=1"
    elif todo == "0":
        sql += " AND m.is_todo=0"
    if matched == "1":
        sql += " AND mt.matched=1"
    elif matched == "0":
        sql += " AND (mt.matched=0 OR mt.matched IS NULL)"
    sql += " ORDER BY COALESCE(m.year,0) DESC, m.title_cn"
    rows = conn.execute(sql, args).fetchall()
    out = []
    for r in rows:
        d = _row_to_dict(r)
        d.pop("videos", None)  # 列表不需要视频清单，详情接口再取，减小载荷
        d["poster_url"] = ("/api/img?path=" + r["poster"]) if r["poster"] else ""
        d["genres_list"] = json.loads(r["genres"] or "[]") if r["genres"] else []
        out.append(d)
    conn.close()
    return jsonify({"count": len(out), "items": out})


@app.route("/api/movie/<int:mid>")
def movie_detail(mid):
    conn = core.get_conn()
    r = conn.execute("SELECT * FROM movies WHERE id=?", (mid,)).fetchone()
    if not r:
        conn.close(); abort(404)
    d = _row_to_dict(r)
    conn.close()

    # 详情只读本地缓存；未命中则在后台线程异步补全，接口不等待网络
    meta = tmdb.get_cached(d["folder"])
    if meta.get("matched") != 1:
        _async_lookup(d["folder"], d["title_cn"], d["title_en"], d["year"])

    meta["poster_url"] = ("/api/img?path=" + meta.get("poster")) if meta.get("poster") else ""
    meta["genres_list"] = json.loads(meta.get("genres") or "[]")
    meta["cast_list"] = json.loads(meta.get("cast") or "[]")
    d["meta"] = meta

    vlist = d.get("videos") or []
    if vlist:
        src = player.resolve_video(d["folder"], vlist[0])
        probe = player.probe_codec_cached(src) if src else None
        d["assess"] = player.assess(vlist[0], probe)
        d["subtitles"] = player.find_subtitles(d["folder"], vlist[0])
    else:
        d["assess"] = {"direct": False, "reason": "无视频文件", "ext": "", "vcodec": "", "acodec": ""}
        d["subtitles"] = []
    return jsonify(d)


@app.route("/api/meta/refresh/<int:mid>")
def meta_refresh(mid):
    conn = core.get_conn()
    r = conn.execute("SELECT * FROM movies WHERE id=?", (mid,)).fetchone()
    conn.close()
    if not r:
        abort(404)
    conn = core.get_conn()
    conn.execute("DELETE FROM meta WHERE folder=?", (r["folder"],))
    conn.commit(); conn.close()
    meta = tmdb.lookup(r["folder"], r["title_cn"], r["title_en"], r["year"])
    meta["poster_url"] = ("/api/img?path=" + meta.get("poster")) if meta.get("poster") else ""
    return jsonify(meta)


@app.route("/api/play")
def play():
    folder = request.args.get("folder", "")
    video = request.args.get("video", "")
    if not folder or not os.path.isdir(folder):
        return jsonify({"ok": False, "msg": "目录不存在"}), 400
    target = os.path.join(folder, video) if video else folder
    if video and not os.path.isfile(target):
        return jsonify({"ok": False, "msg": "视频不存在"}), 400
    if not os.path.isfile(POTPLAYER):
        return jsonify({"ok": False, "msg": "未找到 PotPlayer"}), 500
    try:
        subprocess.Popen([POTPLAYER, target])
        return jsonify({"ok": True, "target": target})
    except Exception as e:
        return jsonify({"ok": False, "msg": str(e)}), 500


_STREAM_MIME = {
    ".mp4": "video/mp4", ".m4v": "video/x-m4v", ".mov": "video/quicktime",
    ".webm": "video/webm", ".mkv": "video/x-matroska", ".avi": "video/x-msvideo",
    ".ts": "video/mp2t", ".rmvb": "audio/x-pn-realaudio", ".flv": "video/x-flv",
}


@app.route("/api/stream")
def stream():
    """本地视频直链流，支持 HTTP Range(206)，供浏览器播放器拖动进度。"""
    folder = request.args.get("folder", "")
    video = request.args.get("video", "")
    fp = player.resolve_video(folder, video)
    if not fp:
        abort(404)
    size = os.path.getsize(fp)
    mime = _STREAM_MIME.get(os.path.splitext(fp)[1].lower(), "application/octet-stream")

    def chunk(start, end):
        with open(fp, "rb") as f:
            f.seek(start)
            remaining = end - start + 1
            while remaining > 0:
                buf = f.read(min(1024 * 1024, remaining))
                if not buf:
                    break
                yield buf
                remaining -= len(buf)

    rng = request.headers.get("Range")
    m = re.match(r"bytes=(\d+)-(\d*)", rng or "")
    if m:
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else size - 1
        end = min(end, size - 1)
        if start > end or start >= size:
            return Response(status=416, headers={"Content-Range": f"bytes */{size}"})
        return Response(chunk(start, end), status=206, headers={
            "Content-Type": mime,
            "Content-Length": str(end - start + 1),
            "Content-Range": f"bytes {start}-{end}/{size}",
            "Accept-Ranges": "bytes",
        })
    return Response(chunk(0, size - 1), headers={
        "Content-Type": mime, "Content-Length": str(size), "Accept-Ranges": "bytes",
    })


@app.route("/api/subtitle")
def subtitle():
    """字幕转 WebVTT 后返回，供 <track> / 播放器加载。"""
    folder = request.args.get("folder", "")
    sub = request.args.get("file", "")
    fp = player.resolve_subtitle(folder, sub)
    if not fp:
        abort(404)
    ext = os.path.splitext(fp)[1].lower()
    if ext in (".sub", ".idx"):
        return jsonify({"ok": False, "msg": "图形字幕（VobSub）浏览器暂不支持"}), 415
    try:
        raw = player.read_subtitle_text(fp)
    except OSError:
        abort(404)
    vtt = player.to_vtt(raw, ext)
    if vtt is None:
        return jsonify({"ok": False, "msg": "字幕格式不支持"}), 415
    return Response(vtt, headers={
        "Content-Type": "text/vtt; charset=utf-8", "Cache-Control": "public, max-age=86400",
    })


@app.route("/api/hls/<int:mid>/<fname>")
def hls_serve(mid, fname):
    """HLS 转码兜底：index.m3u8 触发按需转码，seg_*.ts 返回分片。"""
    conn = core.get_conn()
    r = conn.execute("SELECT folder, videos FROM movies WHERE id=?", (mid,)).fetchone()
    conn.close()
    if not r:
        abort(404)
    vids = json.loads(r["videos"] or "[]")
    if not vids:
        abort(404)
    src = player.resolve_video(r["folder"], vids[0])
    if not src:
        abort(404)

    if fname == "index.m3u8":
        outdir, msg = transcode.ensure(mid, src)
        if not outdir:
            return jsonify({"ok": False, "msg": msg}), 503
        m3u8 = transcode.wait_m3u8(outdir)
        if not m3u8:
            return jsonify({"ok": False, "msg": "转码初始化超时"}), 504
        # 读入内存后立即释放句柄：Windows 下 send_file 持有的读锁会挡住
        # ffmpeg 用 tmp→rename 方式替换 index.m3u8（Operation not permitted）。
        try:
            with open(m3u8, "rb") as f:
                data = f.read()
        except OSError:
            abort(404)
        return Response(data, mimetype="application/vnd.apple.mpegurl",
                        headers={"Cache-Control": "no-cache"})

    seg = os.path.join(transcode.dir_for(mid), os.path.basename(fname))
    if not os.path.isfile(seg):
        abort(404)
    transcode.touch(mid)
    return send_file(seg, mimetype="video/MP2T")


@app.route("/api/img")
def img_proxy():
    path = request.args.get("path", "")
    if not path:
        abort(404)
    # 1) 本地缓存命中，直接返文件，不再走代理
    local = os.path.join(POSTER_DIR, os.path.basename(path))
    if os.path.isfile(local) and os.path.getsize(local) > 0:
        return send_file(local, max_age=86400)
    url = path if path.startswith("http") else core.CFG["image_base"] + path
    proxy = core.CFG.get("proxy")
    proxies = {"http": proxy, "https": proxy} if proxy else None
    try:
        r = requests.get(url, proxies=proxies, timeout=(5, 6))
        if r.status_code != 200:
            abort(404)
        # 2) 下载成功后落盘缓存
        try:
            with open(local, "wb") as f:
                f.write(r.content)
        except Exception:
            pass
        return (r.content, 200, {"Content-Type": r.headers.get("Content-Type", "image/jpeg"),
                                 "Cache-Control": "public, max-age=86400"})
    except Exception:
        abort(404)


if __name__ == "__main__":
    # 单例：5000 已有实例在跑就直接退出，避免自启与手动启动叠加多开
    import socket
    _chk = socket.socket(); _chk.settimeout(1)
    try:
        _chk.connect(("127.0.0.1", 5000)); sys.exit(0)
    except OSError:
        pass
    finally:
        _chk.close()
    core.init_db()
    transcode.cleanup_on_start()
    if core.get_conn().execute("SELECT COUNT(*) c FROM movies").fetchone()["c"] == 0:
        scanner.scan()
    threading.Thread(target=_cache_worker, daemon=True).start()
    threading.Thread(target=_diag_dump, daemon=True).start()
    threading.Thread(target=_transcode_sweeper, daemon=True).start()
    if sys.stdout is not None and not os.environ.get("MOVIE_LIB_NO_BROWSER"):
        threading.Thread(target=lambda: (time.sleep(1.5), webbrowser.open("http://127.0.0.1:5000")), daemon=True).start()
    try:
        print("本地影视库: http://127.0.0.1:5000")
    except Exception:
        pass
    # 用 waitress 固定线程池替代 Werkzeug 开发服务器：后者每请求新建线程，
    # Windows 下线程频繁创建时主线程会卡在 Thread.start()，导致整个服务停摆。
    from waitress import serve
    # host=0.0.0.0 允许局域网内其他设备（手机/平板）访问；仅绑定本机时用 127.0.0.1
    serve(app, host="0.0.0.0", port=5000, threads=16)
