# -*- coding: utf-8 -*-
"""复现亚马逊美国站搜索补全关键词采集。

对应数据：data/autocomplete_keywords.json（2026-11-26 的真实采集结果）。

亚马逊公开建议接口（无需登录）：
    https://completion.amazon.com/api/2017/suggestions

注意：
- 接口结果随地区、语言、时间和亚马逊策略变化，重新请求的结果不会与存档完全一致。
- 本脚本只请求公开建议词，不抓取搜索结果页或任何登录后数据；请控制频率、仅用于学习研究。
- 若当前网络无法访问 amazon.com，可直接使用仓库中已存档的 JSON。

用法：
    python src/fetch_amazon_suggestions.py
    python src/fetch_amazon_suggestions.py --out data/autocomplete_keywords_refetch.json
"""
import argparse
import json
import os
import time
import urllib.parse
import urllib.request

API = 'https://completion.amazon.com/api/2017/suggestions'
COMMON = {
    'mid': 'ATVPDKIKX0DER',      # Amazon.com 美国站
    'language': 'en_US',
    'alias': 'aps',
}
SEED_KEYWORDS = [
    'interactive dog toy',
    'automatic dog ball',
    'moving dog toy',
    'dog toys for boredom',
    'self play dog toy',
    'squirrel dog toy',
    'snuffle toy',
    'cat toy interactive',
]
HEADERS = {
    'User-Agent': ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                   'AppleWebKit/537.36 (KHTML, like Gecko) '
                   'Chrome/120.0 Safari/537.36'),
    'Accept': 'application/json,text/plain,*/*',
}


def fetch_one(prefix, timeout=15):
    params = dict(COMMON)
    params['prefix'] = prefix
    url = API + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode('utf-8', 'ignore'))
    suggestions = payload.get('suggestions', []) if isinstance(payload, dict) else []
    return [item.get('value') for item in suggestions if item.get('value')]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.join(here, '..', 'data',
                               'autocomplete_keywords_refetch.json')
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default=os.path.normpath(default_out))
    parser.add_argument('--sleep', type=float, default=1.5,
                        help='每次请求间隔秒数，避免过快访问')
    args = parser.parse_args()

    result = {}
    for kw in SEED_KEYWORDS:
        try:
            result[kw] = fetch_one(kw)
            print(f'{kw}: {len(result[kw])} suggestions')
        except Exception as exc:  # 网络或限流时保留空列表并继续
            result[kw] = []
            print(f'{kw}: FAILED ({exc})')
        time.sleep(args.sleep)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print('saved ->', args.out)


if __name__ == '__main__':
    main()
