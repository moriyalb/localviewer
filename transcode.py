# -*- coding: utf-8 -*-
"""按需 HLS 转码兜底：把浏览器不友好的片源实时编码为 HLS 分片供 hls.js 播放。

首版为"边转边播"的直播式切片：从影片开头编码，拖动到已转出位置之外会无分片。
转码进程按影片 id 登记，并发上限 MAX_JOBS；空闲/退出后由 stop 回收。
"""
import os, shutil, subprocess, threading, time

import core, player

HLS_ROOT = os.path.join(core.BASE_DIR, "data", "hls")
os.makedirs(HLS_ROOT, exist_ok=True)

_lock = threading.Lock()
_jobs = {}  # mid -> {proc, outdir, started, last_active, src}
MAX_JOBS = 2
IDLE_TTL = 1800  # 空闲 30 分钟回收转码进程与分片


def _outdir(mid):
    return os.path.join(HLS_ROOT, str(mid))


def dir_for(mid):
    return _outdir(mid)


def job_status(mid):
    j = _jobs.get(mid)
    if not j:
        return "idle"
    return "running" if j["proc"].poll() is None else "exited"


def ensure(mid, src):
    """确保指定影片的转码任务在跑。返回 (outdir 或 None, msg)。"""
    with _lock:
        j = _jobs.get(mid)
        if j and j["proc"].poll() is None:
            j["last_active"] = time.time()
            return j["outdir"], "running"

        if j:
            try:
                j["proc"].kill()
            except Exception:
                pass

        outdir = _outdir(mid)
        if os.path.isdir(outdir):
            shutil.rmtree(outdir, ignore_errors=True)
        os.makedirs(outdir, exist_ok=True)

        alive = [x for x in _jobs.values() if x["proc"].poll() is None]
        if len(alive) >= MAX_JOBS:
            return None, "转码并发已满，请稍后再试"

        ffmpeg = player.ffmpeg_bin()
        if not ffmpeg:
            return None, "未找到 FFmpeg，无法转码"

        m3u8 = os.path.join(outdir, "index.m3u8")
        seg = os.path.join(outdir, "seg_%04d.ts")
        cmd = [
            ffmpeg, "-hide_banner", "-y", "-i", src,
            "-map", "0:v:0", "-map", "0:a:0?",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ac", "2", "-ar", "44100",
            "-f", "hls", "-hls_time", "6", "-hls_list_size", "0",
            "-hls_flags", "append_list",
            "-hls_segment_filename", seg, m3u8,
        ]
        log = open(os.path.join(outdir, "ffmpeg.log"), "ab")
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        proc = subprocess.Popen(cmd, stdout=log, stderr=log, creationflags=flags)
        _jobs[mid] = {"proc": proc, "outdir": outdir, "started": time.time(),
                       "last_active": time.time(), "src": src}
        return outdir, "started"


def stop(mid):
    with _lock:
        j = _jobs.pop(mid, None)
        if j:
            try:
                j["proc"].kill()
            except Exception:
                pass


def touch(mid):
    """分片访问时刷新保活时间。"""
    j = _jobs.get(mid)
    if j:
        j["last_active"] = time.time()


def sweep():
    """回收空闲超时的转码任务并清理分片目录。"""
    now = time.time()
    with _lock:
        stale = [mid for mid, j in _jobs.items() if now - j["last_active"] > IDLE_TTL]
    for mid in stale:
        stop(mid)
        shutil.rmtree(_outdir(mid), ignore_errors=True)


def wait_m3u8(outdir, timeout=12):
    """等待 m3u8 生成（转码启动后首个分片需要几秒）。返回路径或 None。"""
    m3u8 = os.path.join(outdir, "index.m3u8")
    end = time.time() + timeout
    while time.time() < end:
        if os.path.isfile(m3u8) and os.path.getsize(m3u8) > 0:
            return m3u8
        time.sleep(0.5)
    return None


def cleanup_on_start():
    """服务启动时清理上次遗留的孤儿 ffmpeg 进程与分片目录。

    pythonw 被杀时其子 ffmpeg 不会自动退出，重启后内存 _jobs 已清空，
    残留进程仍在写旧目录；若不清理，新请求会再起一个进程双写同一目录，
    导致分片编号冲突、hls.js 报 fragError。
    """
    try:
        import psutil
        root = HLS_ROOT.lower()
        for p in psutil.process_iter(["name", "cmdline"]):
            try:
                if (p.info["name"] or "").lower() in ("ffmpeg.exe", "ffmpeg"):
                    cmd = " ".join(p.info["cmdline"] or []).lower()
                    if root in cmd:
                        p.kill()
            except (psutil.Error, OSError):
                pass
    except Exception:
        pass
    if os.path.isdir(HLS_ROOT):
        for name in os.listdir(HLS_ROOT):
            shutil.rmtree(os.path.join(HLS_ROOT, name), ignore_errors=True)
