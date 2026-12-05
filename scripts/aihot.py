"""Read the first page of AIHOT's selected feed through its public API."""
import gzip
import json
from datetime import datetime, timedelta, timezone
from http.client import HTTPException
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zlib import error as CompressionError


PAGE = 'https://aihot.news/?page=1'
API = 'https://aihot.news/api/v1/items?mode=selected&by=timeline&limit=20'
BEIJING = timezone(timedelta(hours=8))


def article_url(value):
    if not isinstance(value, str):
        return ''
    parts = urlsplit(value)
    if (parts.scheme in ('http', 'https') and parts.hostname
            and parts.username is None and parts.password is None
            and not any(c.isspace() or ord(c) < 32 for c in value)):
        return value
    return ''


def beijing_time(value):
    moment = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if moment.utcoffset() is None:
        raise ValueError('条目时间缺少时区')
    return moment.astimezone(BEIJING).isoformat(timespec='seconds')


def parse_items(payload):
    if payload['query']['mode'] != 'selected' or not isinstance(payload['items'], list):
        raise ValueError('未识别 AIHOT 精选列表')
    items = []
    seen = set()
    for entry in payload['items']:
        url = article_url(entry['links']['aihot'])
        title = entry['title']
        if urlsplit(url).hostname != 'aihot.news' or not isinstance(title, str) or not title.strip():
            raise ValueError('精选条目缺少标题或阅读页')
        if url in seen:
            continue
        seen.add(url)
        items.append({
            'title': title.strip(), 'url': url, 'original_url': article_url(entry['links'].get('original')),
            'source': entry['source']['name'], 'summary': entry.get('summary') or '',
            'published_at': beijing_time(entry['publishedAt']) if entry.get('publishedAt') else '',
            'discovered_at': beijing_time(entry['discoveredAt']),
        })
    return items


def collect_ai_news(now):
    section = {'url': PAGE, 'checked_at': now.isoformat(timespec='seconds')}
    request = Request(API, headers={'Accept': 'application/json', 'Accept-Encoding': 'gzip',
                                    'User-Agent': 'MusicHotspotWorkbench/1.0'})
    try:
        with urlopen(request, timeout=12) as response:
            body = response.read()
            if response.headers.get('Content-Encoding', '').lower() == 'gzip':
                body = gzip.decompress(body)
        items = parse_items(json.loads(body))
    except (OSError, HTTPException, EOFError, CompressionError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return {**section, 'status': 'unavailable', 'items': [], 'detail': str(exc)}
    return {**section, 'status': 'available', 'items': items, 'captured_at': section['checked_at']}


if __name__ == '__main__':
    print(json.dumps(collect_ai_news(datetime.now(BEIJING)), ensure_ascii=False, indent=2))
