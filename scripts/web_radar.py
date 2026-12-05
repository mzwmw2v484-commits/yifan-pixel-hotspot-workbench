"""Public topic and video charts for the daily workbench, using the standard library."""
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from urllib.parse import quote, urlsplit


BJ = timezone(timedelta(hours=8))
DAY = timedelta(days=1)


def row(rank, title, url, metric='', **fields):
    if not isinstance(title, str) or not title.strip() or urlsplit(url).scheme not in ('http', 'https'):
        raise ValueError('条目标题或链接缺失')
    return dict(rank=int(rank), title=title.strip(), url=url, metric=metric, **fields)


def douyin(s, now):
    data = json.loads(s)
    at = datetime.strptime(data['active_time'], '%Y-%m-%d %H:%M:%S').replace(tzinfo=BJ)
    return at, [row(i, t['word'], 'https://www.douyin.com/search/' + quote(t['word']),
                    f"热度 {t['hot_value']:,}") for i, t in enumerate(data['word_list'], 1)]


def baidu(s, now):
    match = re.search(r'<!--s-data:(.*?)-->', s, re.S)
    if not match:
        raise ValueError('缺少实时热搜列表')
    entries = json.loads(match[1])['data']['cards'][0]['content']
    return now, [row(int(t['index']) + 1, t['word'], t['url'], f"热搜指数 {int(t['hotScore']):,}")
                 for t in entries if not t.get('isTop')]


def toutiao(s, now):
    return now, [row(i, t['Title'], t['Url'], f"热度 {int(t['HotValue']):,}", fresh=t.get('Label') == 'new')
                 for i, t in enumerate(json.loads(s)['data'], 1)]


def weibo(s, now):
    data = json.loads(s)
    at = datetime.fromtimestamp(data['updatedTime'] / 1000, BJ)
    result = []
    for t in data['items']:
        rank = re.search(r'[?&]band_rank=(\d+)', t['url'])
        if rank:
            result.append(row(rank[1], t['title'], t['url']))
    return at, result


def structured_chart(s, now):
    graph = []
    for script in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', s, re.S):
        graph.extend(json.loads(script).get('@graph', []))
    page = next((v for v in graph if v.get('@type') == 'WebPage'), {})
    chart = next((v for v in graph if v.get('@type') == 'ItemList'), {})
    at = datetime.fromisoformat(page['dateModified'].replace('Z', '+00:00'))
    if at.tzinfo is None:
        captured = re.search(r'读取于\s*(\d{4}-\d\d-\d\d \d\d:\d\d)（北京时间）', s)
        if not captured:
            raise ValueError('榜页缺少可核对的快照时间')
        at = datetime.fromisoformat(captured[1]).replace(tzinfo=BJ)
    return at, [row(t['position'], t['name'], t['url']) for t in chart['itemListElement']]


def douyin_video(s, now):
    at, entries = structured_chart(s, now)
    views = {}
    if re.search(r'<th\b[^>]*>播放(?:量)?</th>', s):
        for block in re.findall(r'<tr\b[^>]*>(.*?)</tr>', s, re.S):
            post = re.search(r'href="(https://www\.douyin\.com/video/\d+)"', block)
            count = re.search(r'class="bl__heat num"[^>]*>\s*<span[^>]*>([\d.,万亿]+)<', block)
            if post and count:
                views[post[1]] = count[1]
    for t in entries:
        if not re.fullmatch(r'https://www\.douyin\.com/video/\d+/?', t['url']):
            raise ValueError('榜内缺少原视频链接')
        if t['url'] in views:
            t['metric'] = '播放 ' + views[t['url']]
    return at, entries


def google(s, now):
    entries = []
    for item in ET.fromstring(s).findall('./channel/item'):
        at = parsedate_to_datetime(item.findtext('pubDate')).astimezone(BJ)
        if not timedelta(0) <= now - at <= DAY:
            continue
        title = item.findtext('title')
        count = item.findtext('{*}approx_traffic')
        entries.append(row(len(entries) + 1, title, 'https://trends.google.com/trends/explore?geo=US&q=' + quote(title),
                           '搜索量级 ' + count if count else '', trend_at=at.isoformat()))
    # RSS sequence reflects recency. Preserve the start time and never treat sequence as popularity.
    return max((datetime.fromisoformat(r['trend_at']) for r in entries), default=now), entries


def bilibili(s, now):
    data = json.loads(s)
    if data.get('code') != 0:
        raise ValueError(f"B 站响应 {data.get('code')}")
    entries = []
    for i, t in enumerate(data['data']['list'], 1):
        published = datetime.fromtimestamp(t['pubdate'], BJ)
        stats = t['stat']
        if not timedelta(0) <= now - published <= 3 * DAY or stats['view'] < 100000:
            continue
        numbers = [('播放', 'view'), ('赞', 'like'), ('评', 'reply'), ('藏', 'favorite'), ('转', 'share')]
        metric = ' · '.join(f'{name} {stats[key]:,}' for name, key in numbers if type(stats.get(key)) is int and stats[key] >= 0)
        entries.append(row(i, t['title'], 'https://www.bilibili.com/video/' + t['bvid'] + '/',
                           metric, author=t['owner']['name'], published_at=published.isoformat()))
    return now, entries


def youtube(s, now):
    match = re.search(r'Music videos trending worldwide \| (\d{4}-\d\d-\d\d \d\d:\d\d) (EST|EDT)', s)
    if not match:
        raise ValueError('榜期或榜名缺失')
    east = timezone(timedelta(hours=-5 if match[2] == 'EST' else -4))
    at = datetime.fromisoformat(match[1]).replace(tzinfo=east)
    pattern = (r'<tr><td>(\d+)</td>.*?<a href="/youtube/trending/video/([\w-]{11})\.html">([^<]+)</a>'
               r'.*?<td class="mp text"><div>([^<]+)</div>')
    entries = []
    for block in re.findall(r'<tr>.*?</tr>', s, re.S):
        t = re.search(pattern, block, re.S)
        if t:
            entries.append(row(t[1], unescape(t[3]), 'https://www.youtube.com/watch?v=' + t[2], unescape(t[4])))
    return at, entries


# A provider can mirror a platform. Cross-platform counting uses the platform name.
FEEDS = {
    'douyin': ('抖音', '热搜榜', 'https://www.iesdouyin.com/web/api/v2/hotsearch/billboard/word/', douyin),
    'baidu': ('百度', '实时热搜', 'https://top.baidu.com/board?tab=realtime', baidu),
    'toutiao': ('今日头条', '热榜', 'https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc', toutiao),
    'weibo': ('微博', '热搜榜 · NewsNow 快照', 'https://newsnow.busiyi.world/api/s?id=weibo', weibo),
    'kuaishou': ('快手', '热榜 · DataXAPI', 'https://dataxapi.com/zh/tools/hot-search/kuaishou/', structured_chart),
    'xiaohongshu': ('小红书', '热点话题 · OKData', 'https://okdata.online/zh/tools/hot-search/xiaohongshu/', structured_chart),
    'google': ('Google 美国', '趋势 RSS', 'https://trends.google.com/trending/rss?geo=US', google),
    'douyin_video': ('抖音', '低粉爆款榜 · OKData', 'https://okdata.online/zh/tools/hot-search/douyin/videos-low-fan/', douyin_video),
    'bilibili': ('B站', '全站排行榜', 'https://api.bilibili.com/x/web-interface/ranking/v2?rid=0&type=all', bilibili),
    'youtube': ('YouTube', '全球音乐视频趋势 · Kworb', 'https://kworb.net/youtube/trending.html', youtube),
}
VIDEO = {'douyin_video', 'bilibili', 'youtube'}


def collect_feeds(download, now):
    def read(key):
        platform, name, url, parser = FEEDS[key]
        feed = dict(platform=platform, name=name, url=url, checked_at=now.isoformat(), rows=[])
        try:
            captured, entries = parser(download(url, user_agent='Mozilla/5.0'), now)
            feed['as_of'] = captured.astimezone(BJ).isoformat(timespec='seconds')
            if not -timedelta(minutes=5) <= now - captured <= DAY:
                feed.update(status='过期', detail='榜期超出最近 24 小时或时间异常')
            else:
                feed.update(status='已读取' if entries else '无合格条目', rows=entries[:50])
        except (OSError, ValueError, KeyError, TypeError, IndexError, ET.ParseError) as exc:
            feed.update(status='未取到', detail=str(exc)[:150])
        return key, feed

    with ThreadPoolExecutor(max_workers=8) as pool:
        return dict(pool.map(read, FEEDS))


def identity(title):
    return ''.join(unicodedata.normalize('NFKC', title).casefold().strip('# ').split())


def select(feeds, previous, now):
    groups = {key: [] for key in ('latest', 'hot', 'viral', 'videos')}
    topics = {}
    recent = {}
    rising = {}
    for key, feed in feeds.items():
        old = previous.get(key, {})
        if (feed['status'] in ('未取到', '过期') and old.get('rows')
                and now.date().isoformat() == old['checked_at'][:10]
                and timedelta(0) <= now - datetime.fromisoformat(old['as_of']) <= DAY):
            feed = feeds[key] = {**old, 'status': '沿用上次', 'detail': feed['status'] + ' · ' + feed.get('detail', '')}
        rows = feed['rows']
        if not rows:
            continue
        old_ranks = {}
        if old.get('rows') and timedelta(0) < datetime.fromisoformat(feed['as_of']) - datetime.fromisoformat(old['as_of']) <= DAY:
            old_ranks = {identity(t['title']): t['rank'] for t in old['rows']}
        for index, t in enumerate(rows):
            if key in VIDEO:
                if index < 5:
                    groups['videos'].append(dict(reason=feed['name'], hits=[[key, t['rank']]]))
                continue
            token = identity(t['title'])
            hit = [key, t['rank']]
            topics.setdefault(token, []).append(hit)
            if t.get('trend_at'):
                recent[token] = '趋势开始 ' + t['trend_at'][5:16].replace('T', ' ')
            elif t.get('fresh'):
                recent[token] = '平台标记新上榜'
            elif key != 'google' and old_ranks and token not in old_ranks:
                recent[token] = '较上次新进本榜可见范围'
            if token in old_ranks and old_ranks[token] - t['rank'] >= 10:
                rising[token] = f"{feed['platform']}从第 {old_ranks[token]} 升至第 {t['rank']}"
    for token, hits in topics.items():
        ranked = [h for h in hits if h[0] != 'google']
        if any(rank <= 3 for key, rank in ranked):
            groups['hot'].append(dict(reason='平台前三', hits=sorted(hits, key=lambda h: h[1])))
        strong = {feeds[key]['platform'] for key, rank in ranked if rank <= 20}
        if len(strong) >= 2 or token in rising:
            reason = f'{len(strong)} 个平台的最近快照均进前 20' if len(strong) >= 2 else rising[token]
            groups['viral'].append(dict(reason=reason, hits=sorted(hits, key=lambda h: h[1])))
        if token in recent and (ranked or hits[0][1] <= 5):
            groups['latest'].append(dict(reason=recent[token], hits=sorted(hits, key=lambda h: h[1])))
    for name in ('hot', 'viral', 'latest'):
        groups[name].sort(key=lambda g: (-len(g['hits']), min(h[1] for h in g['hits'])))
        if name != 'hot':
            groups[name] = groups[name][:15]
    return {'feeds': feeds, 'groups': groups}
