# localviewer · 本地影视库

本机 Python + Flask 小工具：扫描本地硬盘里的影片 / 系列，浏览器内浏览、筛选、查看详情；元数据按需从 TMDB 拉取并本地缓存。支持局域网（手机 / 平板）访问。

## 目录结构

| 路径 | 说明 |
|---|---|
| `app.py` | Flask 服务与接口 |
| `core.py` | 配置、数据库、目录名解析 |
| `scanner.py` | 目录扫描与归属 |
| `tmdb.py` | TMDB 检索、详情、缓存、海报代理 |
| `player.py` | 路径安全校验、ffprobe 编码判定、字幕发现与 srt/ass/ssa→vtt、FFmpeg 定位 |
| `transcode.py` | 按需 HLS 转码兜底（FFmpeg 实时切片、进程登记、空闲回收） |
| `templates/index.html` | 前端页面 |
| `static/hls.min.js` | 本地 hls.js（离线播放 HLS，不走公网 CDN） |
| `archive_rules.json` | 独立片年份归档规则 |
| `_dev/` | 开发 / 诊断 / 整理脚本（历史留档） |
| `backup/movie_cache.zip` | 数据库 + 海报缓存备份（825 张海报 + cache.db） |
| `run.bat` / `stop.bat` / `service.vbs` | 前台启动 / 停止 / 常驻后台启动 |

## 首次恢复部署

1. 安装 Python 3.10，依赖：`flask requests waitress`。
2. 复制配置模板：`config.example.json` → `config.json`，填入自己的 TMDB `tmdb_api_key` / `tmdb_token`；按本机实际修改 `roots`、`potplayer`、`proxy`。
3. 恢复缓存：解压 `backup/movie_cache.zip` 到程序目录 `data/`（得到 `data/cache.db` 和 `data/posters/`）。
4. 双击 `run.bat` 前台启动，或用 `service.vbs` 常驻后台；默认 http://127.0.0.1:5000 ，局域网用本机 WLAN IP 访问。

## 配置项（config.json）

| 字段 | 说明 |
|---|---|
| `roots` | 扫描的根目录列表 |
| `proxy` | 访问 TMDB / 海报图床的本地代理 |
| `tmdb_api_key` / `tmdb_token` | TMDB 凭证（不入库，见 .gitignore） |
| `potplayer` | PotPlayer 可执行文件路径 |
| `video_ext` | 识别为视频的扩展名 |
| `cache_interval_sec` / `cache_ttl_hours` / `cache_retry_cooldown_min` | 后台缓存节奏与重试冷却 |

## 播放机制

- **本机浏览器**：详情页保留 PotPlayer 按钮，直接调本机 PotPlayer 打开片源。
- **手机 / 平板（局域网浏览器）**：内嵌播放器直接播放。
  - 浏览器原生支持的片源（MP4/MOV/WebM + H.264 + AAC/MP3）走 `/api/stream` 直链分片（HTTP Range 206，可拖进度），外挂字幕经 `/api/subtitle` 转成 WebVTT 加载。
  - 其余片源（MKV/AVI/RMVB、HEVC/AV1、AC3/DTS/FLAC 等）由后端 FFmpeg 实时转码为 HLS，前端用本地 hls.js 播放；转码并发上限 2，空闲 30 分钟自动回收进程与分片。
- 编码判定优先用 ffprobe 读真实编码，探测不到再退回扩展名 + 文件名关键词粗判。

## 依赖补充

- Python 依赖：`flask requests waitress psutil`。
- 浏览器转码兜底需要 **FFmpeg 完整版**（含 `libx264`、`aac`、`ffprobe`）；程序自动从 PATH、WinGet Links/Packages、`third_party/ffmpeg/bin` 探测，无需手动配置。未装 FFmpeg 时直链播放不受影响，仅不兼容片源无法转码。

## 已知局限

- HLS 为"边转边播"的直播式切片，只能从开头顺序播放，拖到尚未转出的位置会无分片；后续可优化按需 seek。
- ASS 特效字幕中的绘图 / 样式指令会被部分剥离，个别特效行可能显示残留；VobSub（idx/sub 图形字幕）浏览器暂不支持。
- 长片 4K/REMUX 直链受局域网带宽限制，首版未做码率自适应。

## 说明

- 影片年份、中英文片名由本地目录名解析；简介、主演、类型、评分、海报来自 TMDB，个人本机非商用使用。
- `data/`（运行时数据库、海报、日志）不进 git；最新缓存通过 `backup/movie_cache.zip` 备份。
- `config.json` 含凭证，已被 `.gitignore` 排除，仓库内只保留脱敏模板。
