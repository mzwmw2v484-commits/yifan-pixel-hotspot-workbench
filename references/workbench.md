# 工作台和日期归档

- `热点监控工作台.html` 可直接在浏览器打开。每次发布会把归档日期一起写入这份 HTML。分享可读的日报可发 HTML，继续编辑要同时保留「日报归档」。
- `日报归档/YYYY-MM-DD.json` 每个日期一份。同日更新已有日期，其他日期继续保留。日历依据北京时间，平台原帖和榜单分别保留各自的时间。
- 页面右上的「外观」可以改预设、强调色、留白、版式和标题字形。将导出的「工作台风格.json」放到工作台所在目录，可让下一份也沿用。也可以直接请助手 改这份设置并重建。页面即时调整依赖浏览器本地保存能力，导出设置可以跨浏览器使用。

风格字段均可省略，`accent` 留空使用预设色。

| 设置 | 取值 |
| --- | --- |
| preset | `xiaowu` 墨黑，`paper` 米纸 |
| accent | 例如 `#FFC200` |
| density | `comfortable` 舒展，`compact` 紧凑 |
| layout | `columns` 并排，`stacked` 纵排 |
| font | `ink` 书写风格，`system` 系统字体 |

改更细的布局时，将 `templates/workbench.html` 复制为工作台同目录的「工作台模板.html」，在副本内改样式。保留一个 `__WORKBENCH_DATA__` 入口和日期与四栏切换。发布与重建会优先使用这份副本。`--template` 可指定本地预览模板。

# 日报字段

取数后运行 `prepare.py` 可获得完整草稿格式。Windows 可用 `py -3` 代替 `python3`。所有 URL 都用可直接打开的公开 HTTPS 链接。所有发布时间、播放核验和互动取数时间使用带时区的 ISO 时间，例如 `2026-12-05T15:18:00+08:00`。榜期只有日期时用 `YYYY-MM-DD`。

- 顶层为 `date`、`updated_at`、`music`、`topics`、`videos`、`sources` 和 `notes`。日期格式 `YYYY-MM-DD`。来源为 `{label,url}` 数组，`notes` 为文本数组。
- `music` 包含 `note`、`groups` 和 `charts`。`groups` 固定 `multi`、`rising`、`bgm` 三个数组。每首填写 `title,artist,ranks,summary,url,playback,action`。`ranks` 是 `{label,rank,url}` 数组。`playback` 用 `verified`（本轮实播）、`earlier`（以前实播）或 `unchecked`（未实播）。在 `summary` 写版本、实播时间或时长。榜单填 `name,url,captured_at,released_at,tracks`，榜位列使用 `{rank,title,artists}`，`artists` 为文本数组。
- `topics` 和 `videos` 均为 `{note,items}`。每项必填 `title,url,reason,published_at,checked_at,likes`。话题另有 `extra`，可写分享或榜单依据，也可留空。视频另填 `author,comments,saves,shares,status`。状态 `new` 为本轮新入选，`reviewed` 为已报作品复核。同一时点的互动数保留平台显示精度，如 `168.6 万`、`3,594`。只有平台明确显示零时填 `0`。
- 数据不足时保留空数组，用 `note` 写本轮情况。展示历史榜单回放时标明其快照日期和未核内容。

从别处收到某天的日报 JSON 时，可以先用 `workbench.py validate --input <日报.json>`，再用 `publish` 导入。更新已有日期前先比较核验时间。改外观时只运行 `rebuild`。

## 全网监控归档

`ai_news` 记录 AIHOT 首页精选、来源链接及查询时间。查询成功记为 `available`，失败记为 `unavailable`；当日已成功取数时，可沿用同日快照并记为 `cached`，同时保留原采集时间。旧归档可以省略此字段。

新增可选字段 `radar`。旧日报仍可直接重建。`feeds` 按来源保存平台、榜名、链接、读取时间、数据时间、状态及可见条目。每个条目包括榜位、标题、链接与该来源返回的指标。Google RSS 的序号用于定位条目，页面只显示趋势开始时间。

`groups.latest/hot/viral/videos` 分别保存最新、最热、爆款话题与爆款视频，每项的 `reason` 说明入选依据，`hits` 列出作为证据的 [来源键, 榜位]。人工核实异名话题后可以合并这些引用。不同分组可以包含同一话题。前后快照相距最多 24 小时才比较榜位。来源异常时可沿用同日仍有效的前值及其原时间，界面注明沿用状态。
