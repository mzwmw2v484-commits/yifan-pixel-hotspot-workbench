# 数据源和备用入口

## 音乐

- **抖音双榜。** 星愿通常在北京时间 09:40、21:40 更新。官网失败时查同源镜像。 [热歌](https://xingyuan.beer/board/douyin/douyin-music-hot) · [飙升](https://xingyuan.beer/board/douyin/douyin-music-rise) · [采集说明](https://xingyuan.beer/data) · [镜像](https://github.com/gezhongjian/xingyuan-charts-data)
- **辅助榜。** 汽水通过星愿快照读取。QQ 走官网榜号 60 的公开前段，27 是新歌榜。网易云三榜各取前 100。 [汽水热歌](https://xingyuan.beer/board/qishui/qishui-hot) · [汽水新歌](https://xingyuan.beer/board/qishui/qishui-new) · [QQ 抖音热歌](https://y.qq.com/n/ryqq_v2/toplist/60) · 网易云[热歌](https://music.163.com/discover/toplist?id=3778678)／[新歌](https://music.163.com/discover/toplist?id=3779629)／[飙升](https://music.163.com/discover/toplist?id=19723756)
- **找试听。** 优先汽水，再查 QQ、网易云等平台。抖音原声页打不开时保留榜单链接。GD 仅作个人备用，接口曾拒绝访问。Embeat 用于找相似配乐。 [GD 站方指南](https://www.bilibili.com/opus/998560809508405289) · [Embeat](https://github.com/gdstudio-org/Embeat/blob/main/README_zh.md)

## 热梗和话题

- 梗 Book 订阅打不开时抽查首页。《断网补全计划》从作者合集取盘点。 [梗 Book 订阅](https://www.gengbook.com/feed.php) · [梗 Book 首页](https://www.gengbook.com/) · [断网补全计划](https://space.bilibili.com/646732586/lists/1737772?type=season)
- 找当下玩法用抖音热榜与挑战榜，查最早何时上榜看归档，查梗解释看词典。 [抖音热点榜](https://www.iesdouyin.com/share/billboard/) · [抖音挑战榜](https://xingyuan.beer/board/douyin/douyin-challenge) · [公开归档](https://github.com/solarhell/hot-search-crawler) · [中文梗 Wiki](https://cnmeme.wiki/developers/api/reference)

## 视频

- 从抖音原声页、歌名加「弹唱／清唱／指弹／合奏」和已核创作者找视频。低粉榜可补找候选。 [抖音低粉榜](https://okdata.online/zh/tools/hot-search/douyin/videos-low-fan/)
- 小红书按题材查原帖。飞瓜 B 站音乐日榜可补新作品与单日新增播放。 [飞瓜 B 站](https://bz.feigua.cn/)

## 全网监控接入

- 话题取抖音热搜、百度实时热搜、今日头条热榜、微博热搜（NewsNow 快照）、快手（DataXAPI 快照）、小红书（OKData 快照）、Google Trends 美国区。保留地区和源时间，最近 24 小时内的数据才可入选。百度、今日头条与 B 站以当次读取时间标示。
- 视频取抖音低粉爆款榜（OKData 页面）、B 站官方全站排行榜和 YouTube 全球音乐视频趋势（Kworb）。B 站选 72 小时内发布且达 10 万播放的作品；其他两榜用当前榜位，展示可见播放量或地区排名。每条链接指向原作。接入地址和解析规则见 [web_radar.py](../scripts/web_radar.py)。
- 直播和翻唱选歌还读取 [QQ 飙升榜](https://y.qq.com/n/ryqq_v2/toplist/62)、[酷狗识曲榜](https://www.kugou.com/yy/rank/home/1-37361.html?from=rank)及[酷狗飙升榜](https://www.kugou.com/yy/html/rank.html)的公开前段。原声每日新增使用人数可在有实际权限的后台补核。

## AI 资讯

每次日报从 AIHOT 的公开接口读取首页精选，按站内时间线排序。标题链接到 AIHOT 阅读页，原文链接指向发布方。所有时间转换为北京时间。[AIHOT 首页](https://aihot.news/?page=1) · [官方接口说明](https://aihot.news/agent?tab=api)
