---
name: "yifan-pixel-hotspot-workbench"
display_name: "热点监控工作台"
display_name_en: "Music and Trends Workbench"
description: "当用户想追踪音乐、全网话题、热门视频或 AI 资讯时，生成带日期归档的像素风工作台。"
description_zh: "当用户想追踪音乐、全网话题、热门视频或 AI 资讯时，生成带日期归档的像素风工作台。 #大冰小屋"
description_en: "Build a dated pixel-art dashboard for music charts, trending topics, videos and AI news."
examples_zh: ["跑一份今天的热点日报，单列 AI 资讯。"]
examples_en: ["Build today’s trends dashboard with a separate AI news section."]
version: "1.0.1"
tags: ["大冰小屋"]
author: "mzwmw2v484-commits"
---

# 热点监控工作台

标签：#大冰小屋

需要 Python 3.9 或更高版本和网络。以本技能所在目录为脚本命令的工作目录，将生成文件写入用户选择的工作区。

每次运行生成一份北京时间快照。只说“热点”“监控”时默认跑当天完整日报。优先沿用当前项目已有的「音乐热点」工作台，首次运行在项目内建立该目录。

## 跑日报

1. 使用 Skill 目录中的脚本。运行 `python3 scripts/hotspots.py collect --music-support --bilibili-candidates --output <新取数.json>`。每次 collect 同时查询 AIHOT 首页精选及话题、视频的全网榜单，用户只说“热点”或“监控”也照常查询。已有音乐双榜或热梗进度时可传入 `--music-state` 或 `--meme-state` 只读使用。
2. 运行 `python3 scripts/prepare.py --input <新取数.json> --workspace <工作台目录> --output <新草稿.json>`。工作台目录提供最近一次发布的比较基线，以及当天已核原帖和取数时间。
3. 查看来源状态与入选证据。比对同日归档，保留仍有效的核验、试听、来源及其原时间，过期、未取得、无合格项各写真实状态。相同事件有不同标题时，经原页面核对可合并证据。新闻类内容按平台热榜词条展示，另作事实判断时核实报道。
4. 运行 `python3 scripts/workbench.py publish --workspace <工作台目录> --input <日报.json>`。打开「热点监控工作台.html」检查音乐、话题、视频、AI 资讯四栏及来源状态，回复实跑结果和文件链接。

## 每栏怎么选

- **音乐。** 多榜热门、飙升与新进、BGM 分组。匹配歌名、歌手和版本，区分榜数与平台数，镜像只作一个来源。QQ 和酷狗飙升补直播选歌，酷狗识曲补识别需求。涨跌需有前后榜期，网页播放进度推进才标本轮实播；此前实播带日期，未实播标曲目页或原声页。
- **话题。** 覆盖各题材。“最新”取平台新标、趋势开始时间或较上次新进可见榜。“最热”取各公开热榜前三。“爆款”取同一话题进入至少两个平台前二十，或同榜较上一份有效快照上升至少十位。保留平台、榜位、时间与平台原始单位。另列音乐人可跟的热梗，配代表原帖、近期互动和跟进理由。
- **视频。** 每个平台最多选五条有原视频链接和近期榜单或传播证据的作品。国内包含不限题材的抖音、B 站视频，海外默认观察 YouTube 音乐视频。可复拍音乐精选另核画面、发布时间、当期热度和同一时点的赞评藏转。确认普通人可复拍再入精选，已报复核与新入选分别标注，默认不给拍摄卡。

- **AI 资讯。** 从 AIHOT 的首页精选读取最近 20 条，保持站内顺序，展示来源、摘要、原文发布时间和阅读链接，缺发布时间时标明收录时间。仅询问 AI 资讯时可直接运行 `python3 scripts/aihot.py`。

接入平台及数据口径见[来源表](references/sources.md)。归档字段、模板与外观见[工作台说明](references/workbench.md)。

## 历史与外观

用 `scripts/workbench.py list --workspace <工作台目录>` 查日期。同日发布会更新当天，旧日期可切换。修改「工作台风格.json」后运行 `rebuild --workspace <工作台目录>`。项目使用独立模板时同步展示全网栏目，保留自定义样式；可用 `--template` 指定模板预览。

### 弹唱与 Live 现场

每次日报同时采集抖音和小红书的吉他或钢琴弹唱、自弹自唱、街头演唱、乐队、Livehouse 与音乐节现场。prepare 从两平台可读榜单按标题筛选。每次再分别做平台限定的公开网页检索，例如“吉他弹唱”“乐队现场”“Livehouse 现场”，优先近七天作品。打开可读原帖或核对索引中的平台原帖标题与发布时间，剔除教程、售票、预告、纯伴奏与无关直播。将新增条目按原帖 ID 去重后加入草稿 performances 对应平台的 items。每条写 title、url、author、published_at、checked_at、metric、evidence 和 discovery（检索补录填 search）。evidence 标明榜位或检索依据，只能核到文案时标明“按原帖文案”；缺互动数据留空。搜索结果页不能充当作品链接，没找到写明缺数。沿用当日补录须保留原核对时间。
