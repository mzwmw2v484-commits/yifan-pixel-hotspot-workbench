# 热点监控工作台使用手册

下载[热点监控工作台技能包](https://github.com/mzwmw2v484-commits/yifan-pixel-hotspot-workbench/releases/latest/download/yifan-pixel-hotspot-workbench.zip)，在 WorkBuddy 的「添加技能 → 上传技能」中导入。准备好 Python 3.9+、网络和一个用于保存日报的目录，就可以开始。

## 怎么看一条热点的依据

1. 在 WorkBuddy 里说 **“把今天的音乐、话题、视频和 AI 资讯放进我的热点工作台。”** 第一次运行时，选一个以后也方便找到的工作目录。后续继续使用这个目录，日期切换器才会积累往期日报。
2. 打开生成的 `热点监控工作台.html`，点「音乐」。左侧下拉框可以切换「多榜热门」「飙升与新进」或「配乐 BGM」。点选列表中的歌曲，右边的调谐器会显示当前选题，左右箭头可逐条浏览。
3. 点「查看依据」，先看歌名和歌手，再看具体榜单。不同榜单可能来自同一平台。要选的是哪个版本、有没有实际试听，可以在这里继续核对。

![真实选题依据弹窗。许嵩《天龙八部之宿敌》有曲目入口，列出汽水、QQ、网易云和酷狗的 5 条榜位，试听状态为未实播。](../preview/hotspot-evidence.png)

这张 **2026 年 12 月 5 日**的卡片里，QQ 抖音热歌和 QQ 飙升各算一张榜，所以共有五张榜、四个平台。「未实播」表示这次归档还没有该曲已播放的核验记录。点「曲目页」可以自行试听，榜单链接可以回查当时引用的来源。

### 换频道时看什么

| 要看的频道 | 建议先做的动作 |
| --- | --- |
| 话题 | 从「平台最热」看某个平台的前排，再到「爆款话题」看跨平台出现或同榜明显上升的依据。榜位、热度和开始时间按来源各自的口径读。 |
| 视频 | 从列表进入原作确认拍法。想参考音乐表演时，切到「可复拍音乐精选」，核对画面、发布时间和能取得的互动数据。 |
| AI 资讯 | 点顶部「AI 资讯」进入 AIHOT 首页精选。每次完整采集都会查询这一栏。展开完整频道日报可看摘要、来源和阅读链接；缺少原文发布时间时会标出收录时间。 |

### 分享、迁移和重复运行

只想把当次结果给搭档看，可以分享生成的 HTML，一份文件就能打开里面已经归档的日期。要换电脑继续更新，则连同 `日报归档/` 一起复制；用过自定义外观或模板的，也带上 `工作台风格.json` 和 `工作台模板.html`。同一天再次发布会更新那一天的快照，其他日期会保留。重新打开已经生成的 HTML 展示的是已有快照，需要新数据时再运行采集。

## 常见情况

| 看到的情况 | 接下来怎么做 |
| --- | --- |
| 想找昨天的热点，日期列表只有一天 | 确认本次使用的是之前保存日报的同一工作目录，并检查 `日报归档/` 中是否有那天的 JSON。 |
| AI 资讯暂时没有新条目 | 展开 AI 资讯的完整频道日报，检查查询状态。沿用同日快照时，页面会标出原采集时间。 |

## 在命令行里运行

**采集并准备一份热点日报。** 在本仓库根目录打开 macOS 或 Linux 终端。每次使用一个新的临时目录保存原始采集和草稿，正式日报持续写入同一个工作目录。网络状况和来源可用性会影响当次结果。

```sh
workspace="$HOME/音乐热点"
scratch=$(mktemp -d)
mkdir -p "$workspace"

python3 scripts/hotspots.py collect --music-support --bilibili-candidates \
  --output "$scratch/raw.json"
python3 scripts/prepare.py --input "$scratch/raw.json" \
  --workspace "$workspace" --output "$scratch/report.json"
```

对照原帖、榜单来源和时间核对 `report.json` 草稿，保留实际可见的指标和试听状态。确认后，在同一个终端运行下面三条命令，依次校验、写入并查看已归档的日期。

```sh
python3 scripts/workbench.py validate --input "$scratch/report.json"
python3 scripts/workbench.py publish --workspace "$workspace" --input "$scratch/report.json"
python3 scripts/workbench.py list --workspace "$workspace"
```

输出的 `热点监控工作台.html` 可以直接用浏览器打开。以后只想改外观，可以在工作目录放入导出的 `工作台风格.json`，再运行 `python3 scripts/workbench.py rebuild --workspace "$workspace"` 重建页面。[归档字段与模板说明](../references/workbench.md)

[返回项目首页](../README.md) · **#大冰的小屋**
