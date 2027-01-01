# -*- coding: utf-8 -*-
"""TMDB 元数据：带代理检索、详情拉取、SQLite 缓存。"""
import re, os, json, time, datetime, unicodedata, requests, core

API = "https://api.themoviedb.org/3"
_session = None

STOP_EN = {"a", "an", "the", "of", "and", "to", "in", "on", "part", "ii", "iii",
           "iv", "v", "2", "3", "4", "the", "film", "movie"}


def _sess():
    global _session
    if _session is None:
        _session = requests.Session()
        proxy = core.CFG.get("proxy")
        if proxy:
            _session.proxies = {"http": proxy, "https": proxy}
        _session.headers.update({"Accept": "application/json"})
    return _session


def _get(path, params, retries=1):
    params = dict(params)
    params["api_key"] = core.CFG["tmdb_api_key"]
    params["language"] = core.CFG.get("tmdb_language", "zh-CN")
    last = None
    for i in range(retries + 1):
        try:
            r = _sess().get(API + path, params=params, timeout=(5, 6))
            if r.status_code == 200:
                return r.json()
            last = f"HTTP {r.status_code}"
        except Exception as e:
            last = type(e).__name__
        time.sleep(0.8 * (i + 1))
    return {"_error": last}


def _search(title, year):
    if not title:
        return []
    data = _get("/search/movie", {"query": title, "year": year or ""})
    if "_error" in data:
        return []
    return data.get("results", [])


def _en_tokens(s):
    if not s:
        return []
    words = re.split(r"[^A-Za-z0-9]+", s.lower())
    return [w for w in words if len(w) > 1 and w not in STOP_EN]


def _ttl_sec():
    return float(core.CFG.get("cache_ttl_hours", 24)) * 3600


def _stale(updated_at):
    """缓存是否超过 TTL 需要刷新。"""
    if not updated_at:
        return True
    try:
        t = datetime.datetime.strptime(updated_at, "%Y-%m-%d %H:%M:%S")
        return (datetime.datetime.now() - t).total_seconds() > _ttl_sec()
    except Exception:
        return True


def _norm(s):
    # NFKC 归一化：全角数字/字母转半角，消除全半角差异
    return unicodedata.normalize("NFKC", s or "").lower()


def _flat_cjk(s):
    # 去掉标点/空格，仅留汉字字母数字，用于中文标题宽松包含比较
    return re.sub(r"[^一-鿿A-Za-z0-9]+", "", _norm(s))


def _hits(m, q_en, q_zh, q_jp):
    """返回 (英文, 中文, 日文) 三路标题重合。英文按词边界，中/日文按片段包含。"""
    en_blob = _norm(" ".join([m.get("original_title") or "", m.get("title") or ""]))
    en_words = set(re.split(r"[^a-z0-9]+", en_blob))
    en_hit = any(w in en_words for w in q_en) if q_en else False
    cn_title = _norm(m.get("title") or "")
    orig = _norm(m.get("original_title") or "")
    cn_flat = _flat_cjk(m.get("title") or "")
    # 中文命中只认含汉字的片段，避免英文兜底串污染；去标点后宽松包含
    q_zh_han = [s for s in q_zh if core.HAN_RE.search(s)]
    zh_hit = bool(q_zh_han) and any(
        _flat_cjk(seg) in cn_flat or cn_flat in _flat_cjk(seg) for seg in q_zh_han)
    jp_hit = bool(q_jp) and any(seg and _norm(seg) in orig for seg in q_jp)
    return en_hit, zh_hit, jp_hit


def _pick_best(cands, q_en, q_zh, q_jp, year):
    """年份差严格过滤 + 标题重合打分；不相关的不强配。"""
    q_en = _en_tokens(q_en)
    q_zh = [s for s in re.split(r"[.\s]+", q_zh) if s]
    q_jp = [s for s in re.split(r"[.\s]+", q_jp) if s]
    best, best_score = None, None
    for m in cands:
        rd = m.get("release_date") or ""
        y = int(rd[:4]) if rd[:4].isdigit() else None
        dy = abs(y - year) if (year and y is not None) else 0
        if year and y is not None and dy > 1:
            continue  # 年份差超过 1 年，淘汰
        en_hit, zh_hit, jp_hit = _hits(m, q_en, q_zh, q_jp)
        if not (en_hit or zh_hit or jp_hit):
            continue  # 标题完全不沾边，淘汰
        local_hit = zh_hit or jp_hit
        # 本地名（中/日）与英文双命中最稳；本地名单独命中次之；英文泛词最末
        hit = 3 if (en_hit and local_hit) else (2 if local_hit else 1)
        pop = m.get("popularity", 0)
        score = dy * 20 - hit * 5 - pop * 0.1
        if best_score is None or score < best_score:
            best, best_score = m, score
    return best


def _detail(tmdb_id):
    return _get(f"/movie/{tmdb_id}", {"append_to_response": "credits"})


def _empty_meta(folder):
    return {"folder": folder, "tmdb_id": None, "matched": 0, "title": "",
            "overview": "", "poster": "", "rating": None, "runtime": None,
            "genres": "[]", "cast": "[]", "director": "", "updated_at": ""}


def get_cached(folder):
    """只读本地缓存，不联网。供 HTTP 详情接口使用，避免请求线程被网络阻塞。"""
    conn = core.get_conn()
    row = conn.execute("SELECT * FROM meta WHERE folder=?", (folder,)).fetchone()
    conn.close()
    return dict(row) if row else _empty_meta(folder)


def lookup(folder, title_cn, title_en, year):
    """返回 meta dict；先读新鲜缓存，缺失或过期再联网。matched=0 的空缓存不挡住重试。"""
    conn = core.get_conn()
    row = conn.execute("SELECT * FROM meta WHERE folder=?", (folder,)).fetchone()
    if row and row["matched"] == 1 and not _stale(row["updated_at"]):
        conn.close()
        return dict(row)
    if row and row["matched"] == 1:
        conn.execute("DELETE FROM meta WHERE folder=?", (folder,))  # 过期，清掉后重拉
        conn.commit()

    meta = _empty_meta(folder)
    meta["updated_at"] = core.now_str()

    # 从目录名拆出中/日/英三段，分别检索后合并去重，按年份+标题重合度挑选
    zh, jp, en = core.split_jp_zh_en(folder)
    if not zh and core.is_cjk(title_cn):
        zh = title_cn
    if not en:
        en = title_en
    queries = [x for x in [en, zh, jp, title_cn] if x]
    merged = {}
    for q in queries:
        for m in _search(q, year):
            merged[m["id"]] = m
    pick = _pick_best(list(merged.values()), en, zh, jp, year)
    if pick:
        tid = pick["id"]
        det = _detail(tid)
        if "_error" not in det:
            genres = [g["name"] for g in det.get("genres", [])]
            cast = [c["name"] for c in det.get("credits", {}).get("cast", [])[:6]]
            crew = det.get("credits", {}).get("crew", [])
            director = next((c["name"] for c in crew if c.get("job") == "Director"), "")
            meta.update({
                "tmdb_id": tid,
                "matched": 1,
                "title": det.get("title") or pick.get("title") or "",
                "overview": det.get("overview") or "",
                "poster": det.get("poster_path") or pick.get("poster_path") or "",
                "rating": det.get("vote_average"),
                "runtime": det.get("runtime"),
                "genres": json.dumps(genres, ensure_ascii=False),
                "cast": json.dumps(cast, ensure_ascii=False),
                "director": director,
                "updated_at": core.now_str(),
            })

    conn.execute(
        """INSERT OR REPLACE INTO meta
           (folder, tmdb_id, matched, title, overview, poster, rating, runtime,
            genres, cast, director, updated_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (meta["folder"], meta["tmdb_id"], meta["matched"], meta["title"],
         meta["overview"], meta["poster"], meta["rating"], meta["runtime"],
         meta["genres"], meta["cast"], meta["director"], meta["updated_at"]),
    )
    conn.commit()
    conn.close()
    return meta


def poster_url(path):
    if not path:
        return ""
    if path.startswith("http"):
        return path
    return core.CFG["image_base"] + path
