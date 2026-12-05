#!/usr/bin/env python3
"""Turn public snapshots into an editable, conservatively labeled report."""
import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

from web_radar import select


BEIJING = timezone(timedelta(hours=8))
BOARDS = {
    'hot': ('抖音热歌', 'https://xingyuan.beer/board/douyin/douyin-music-hot'),
    'rise': ('抖音飙升', 'https://xingyuan.beer/board/douyin/douyin-music-rise'),
    'qishui_hot': ('汽水热歌', 'https://xingyuan.beer/board/qishui/qishui-hot'),
    'qishui_new': ('汽水新歌', 'https://xingyuan.beer/board/qishui/qishui-new'),
    'qq_douyin': ('QQ 抖音热歌', 'https://y.qq.com/n/ryqq_v2/toplist/60'),
    'qq_rise': ('QQ 飙升', 'https://y.qq.com/n/ryqq_v2/toplist/62'),
    'kugou_id': ('酷狗识曲', 'https://www.kugou.com/yy/rank/home/1-37361.html?from=rank'),
    'kugou_rise': ('酷狗飙升', 'https://www.kugou.com/yy/html/rank.html'),
    'netease_hot': ('网易云热歌', 'https://xingyuan.beer/board/netease/netease-hot'),
    'netease_new': ('网易云新歌', 'https://xingyuan.beer/board/netease/netease-new'),
    'netease_rise': ('网易云飙升', 'https://xingyuan.beer/board/netease/netease-rise'),
}
BGM = re.compile(r'伴奏|纯音乐|纯音|氛围|remix|剪辑|降速|变速|纯享|\bbgm\b|\bdj\b', re.I)


def identity(song):
    def normalized(text):
        value = unicodedata.normalize('NFKC', text).casefold()
        return ' '.join(value.split())

    return normalized(song['title']), tuple(sorted(normalized(artist) for artist in song['artists']))


def playable_rows(board):
    for song in board.get('tracks', []):
        url = song.get('url')
        if not isinstance(url, str):
            continue
        parsed = urlsplit(url)
        if parsed.scheme in {'http', 'https'} and parsed.hostname and song.get('artists'):
            yield song


def make_song(records, summary):
    links = []
    for key, song in records:
        label, url = BOARDS[key]
        links.append({'label': label, 'rank': song['rank'], 'url': url})
    _, first = records[0]
    return {
        'title': first['title'], 'artist': '、'.join(first['artists']), 'ranks': links,
        'summary': summary, 'url': first['url'], 'playback': 'unchecked',
        'action': '原声页' if urlsplit(first['url']).path.startswith('/music/') else '曲目页',
    }


def prepare(raw, previous=None):
    when = datetime.fromisoformat(raw['collected_at'].replace('Z', '+00:00'))
    if when.tzinfo is None:
        raise ValueError('取数记录缺少时区')
    original = {**raw['music'], **raw.get('music_support', {})}
    collected = {key: original[key] for key in BOARDS if original.get(key, {}).get('tracks')}
    charts, grouped = [], {}
    for key, board in collected.items():
        label, url = BOARDS[key]
        charts.append({
            'name': board['name'], 'url': url, 'captured_at': board['captured_at'],
            'released_at': board.get('released_at') or '',
            'tracks': [{k: song[k] for k in ('rank', 'title', 'artists')} for song in board['tracks']],
        })
        for song in playable_rows(board):
            grouped.setdefault(identity(song), {}).setdefault(key, song)

    multi = []
    available = [(key, entries) for key, entries in grouped.items()
                 if len(entries) >= 2 and not BGM.search(key[0])]
    def platform_count(entries):
        return len({key.split('_')[0] if key not in ('hot', 'rise') else 'douyin' for key in entries})

    available.sort(key=lambda pair: (-platform_count(pair[1]), -len(pair[1]), min(song['rank'] for song in pair[1].values())))
    occupied = set()
    for song_id, entries in available[:8]:
        ordered = sorted(entries.items(), key=lambda pair: (pair[0] in {'hot', 'rise'}, pair[1]['rank']))
        multi.append(make_song(ordered, f'同歌名、同歌手见于 {platform_count(entries)} 个平台、{len(entries)} 张榜。'))
        occupied.add(song_id)

    rising = []
    for key, label, limit in [('rise', '抖音飙升榜', 5), ('netease_rise', '网易云飙升榜', 3), ('qq_rise', 'QQ 飙升榜', 2), ('kugou_rise', '酷狗飙升榜', 2)]:
        selection = [song for song in playable_rows(collected.get(key, {})) if identity(song) not in occupied]
        for song in selection[:limit]:
            same_snapshot = collected[key].get('comparison') == 'same_snapshot'
            timing = '；本轮沿用上一份快照。' if same_snapshot else '；这里显示榜位。'
            rising.append(make_song([(key, song)], f'{label}第 {song["rank"]} 名{timing}'))
            occupied.add(identity(song))

    bgm = []
    for key in ('hot', 'rise', 'qishui_hot'):
        for song in playable_rows(collected.get(key, {})):
            if identity(song) in occupied or not BGM.search(song['title']):
                continue
            bgm.append(make_song([(key, song)], '上榜名称带有配乐或剪辑版提示，可先试听核对。'))
            occupied.add(identity(song))
            if len(bgm) == 7:
                break
        if len(bgm) == 7:
            break

    meme = raw.get('memes', {})
    sources = [{'label': '抖音热榜', 'url': 'https://www.douyin.com/share/billboard'},
               {'label': '抖音挑战榜', 'url': 'https://xingyuan.beer/board/douyin/douyin-challenge'}]
    notes = []
    for kind in ('weekly', 'daily'):
        source = meme.get(kind, {})
        if not source:
            continue
        name = source['name']
        value = {'unavailable': '暂未取到', 'no_new': '已读取，本轮无新增'}.get(source['status'], '已读取，待核原帖')
        notes.append(f'{name}：{value}。')
        sources.append({'label': name, 'url': source['source']})
    unavailable = [BOARDS[k][0] for k in original if k in BOARDS and k not in collected]
    music_note = ('已读取 ' + str(len(charts)) + ' 张音乐榜，试听状态等待实查。') if charts else '本轮音乐榜暂未取到。'
    if unavailable:
        music_note += '缺数：' + '、'.join(unavailable) + '。'
    report = {
        'date': when.astimezone(BEIJING).date().isoformat(), 'updated_at': when.isoformat(),
        'music': {'groups': {'multi': multi, 'rising': rising, 'bgm': bgm}, 'charts': charts, 'note': music_note},
        'topics': {'items': [], 'note': '候选等待核对原帖、近期热度和跟进理由。'},
        'videos': {'items': [], 'note': '等待确认原帖画面、近期热度和同一时点的赞评藏转。'},
        'sources': sources, 'notes': notes,
    }

    same_day = previous if previous and previous.get('date') == report['date'] else {}
    last_news = same_day.get('ai_news', {})
    if 'ai_news' in raw:
        news = raw['ai_news']
        if news['status'] == 'unavailable' and last_news.get('captured_at'):
            news = {**news, 'status': 'cached', 'items': last_news['items'],
                    'captured_at': last_news['captured_at']}
        report['ai_news'] = news
    elif last_news:
        report['ai_news'] = last_news

    if 'web_feeds' in raw:
        prior = previous or {}
        report['radar'] = select(raw['web_feeds'], prior.get('radar', {}).get('feeds', {}), when)
        if prior.get('date') == report['date']:
            for key in ('topics', 'videos'):
                report[key] = prior[key]
            known = {s['url'] for s in report['sources']}
            report['sources'].extend(s for s in prior.get('sources', []) if s['url'] not in known)
    if "web_feeds" in raw:
        report["performances"] = performance_section(raw["web_feeds"], same_day.get("performances", []))
    return report



def performance_section(feeds, previous):
    """Select platform posts whose public titles identify a musical performance."""
    pattern = re.compile(r'弹唱|自弹自唱|清唱现场|乐队现场|音乐现场|街头演唱|现场演唱|演唱会现场|音乐节现场|live\s*house|live\s*现场|现场\s*live', re.I)
    excluded = re.compile(r'抢票|售票|购票|求票|招募|演出预告|弹唱教程|吉他谱')
    platforms = []
    for key, name, post in [
        ('douyin_video', '抖音', r'https://www\.douyin\.com/video/\d+'),
        ('xiaohongshu', '小红书', r'https://www\.xiaohongshu\.com/(?:explore|discovery/item)/[a-fA-F0-9]{24}'),
    ]:
        feed = feeds.get(key, {})
        items = []
        for row in feed.get('rows', []):
            title = row['title']
            if not re.fullmatch(post, row['url'].split('?')[0].rstrip('/')) or not pattern.search(title) or excluded.search(title):
                continue
            items.append(dict(title=title, url=row['url'], author=row.get('author', ''),
                              evidence=feed['name'] + ' #' + str(row['rank']), metric=row.get('metric', ''),
                              published_at=row.get('published_at', ''), checked_at=feed.get('as_of', '')))
        # Preserve same-day editorial discoveries and their original observation times.
        seen = {x['url'].split('?')[0] for x in items}
        for old in previous:
            if old['platform'] == name:
                for item in old['items']:
                    identity = item['url'].split('?')[0]
                    if item.get('discovery') == 'search' and identity not in seen:
                        items.append(item)
                        seen.add(identity)
        platforms.append(dict(platform=name, items=items, source=feed.get('url', ''),
                              status=feed.get('status', '未取到'), checked_at=feed.get('checked_at', ''),
                              as_of=feed.get('as_of', '')))
    return platforms


def prior_report(workspace, day):
    if workspace:
        archive = workspace / '日报归档'
        for path in sorted(archive.glob('????-??-??.json'), reverse=True):
            if path.stem <= day:
                return json.loads(path.read_text(encoding='utf-8'))
    return {}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--workspace', type=Path, help='读取同日或最近的历史基线及已核原帖')
    args = parser.parse_args()
    try:
        raw = json.loads(args.input.read_text(encoding='utf-8'))
        day = datetime.fromisoformat(raw['collected_at'].replace('Z', '+00:00')).astimezone(BEIJING).date().isoformat()
        report = prepare(raw, prior_report(args.workspace, day))
        with args.output.open('x', encoding='utf-8') as file:
            print(json.dumps(report, ensure_ascii=False, indent=2), file=file)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f'准备日报草稿失败：{error}', file=sys.stderr)
        return 1
    print(args.output.resolve())
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
