"""
apc_fetcher.py - APC 金额三级回退获取（场景 C：经费预算）

源码对应方法论 §4。
三级优先级：
  1. 期刊官网 APC 页（curl, 0.5s）
  2. DOAJ API（仅 OA 期刊, 0.3s）
  3. Playwright LetPub detail 页 JS 渲染（6s）
"""
import argparse
import json
import re
import subprocess
import sys
from typing import Optional
import requests


# 已知期刊官网 APC 页模式（可扩展）
OFFICIAL_APC_PAGES = {
    '0008-5472': 'https://aacrjournals.org/cancerres/pages/article-processing-charges',  # Cancer Research
    '1522-8517': 'https://academic.oup.com/neuro-oncology/pages/general-instructions',    # Neuro-Oncology
    '1474-760X': 'https://genomebiology.biomedcentral.com/submission-guidelines',        # Genome Biology
    '2211-1247': 'https://www.cell.com/cell-reports/home',                                # Cell Reports
    '1672-0229': 'https://www.sciencedirect.com/journal/genomics-proteomics-and-bioinformatics',  # GPB
}

DOAJ_API = 'https://doaj.org/api/v2/search/journals/issn:{issn}'
# 默认无代理；需代理时传 --proxy 或设 HTTPS_PROXY 环境变量
DEFAULT_PROXIES: dict = {}


def fetch_apc_official(issn: str, proxies: dict | None = None) -> Optional[str]:
    """
    优先级 1：curl 期刊官网 APC 页面，正则提取 $XXX
    """
    url = OFFICIAL_APC_PAGES.get(issn)
    if not url:
        return None
    px = proxies or DEFAULT_PROXIES
    try:
        r = requests.get(url, proxies=px, timeout=15)
        r.raise_for_status()
        # 抓 $XXX 格式
        matches = re.findall(r'\$[\d,]+', r.text)
        if matches:
            return matches[0]  # 返回首个金额
    except requests.RequestException as e:
        print(f"[WARN] 官方页失败 {issn}: {e}", file=sys.stderr)
    return None


def fetch_apc_doaj(issn: str, proxies: dict | None = None) -> Optional[dict]:
    """
    优先级 2：DOAJ API（仅 OA 期刊，免费无 API Key）
    返回 dict 含 has_apc / max / currency
    """
    url = DOAJ_API.format(issn=issn)
    px = proxies or DEFAULT_PROXIES
    try:
        r = requests.get(url, proxies=px, timeout=15)
        r.raise_for_status()
        d = r.json()
        if not d.get('results'):
            return None
        apc = d['results'][0].get('bibjson', {}).get('apc', {})
        if not apc:
            return None
        return {
            'has_apc': apc.get('has_apc'),
            'max':     apc.get('max'),
            'currency': 'USD',
        }
    except (requests.RequestException, json.JSONDecodeError, KeyError) as e:
        print(f"[WARN] DOAJ 失败 {issn}: {e}", file=sys.stderr)
    return None


def fetch_apc_playwright(issn: str) -> Optional[str]:
    """
    优先级 3：Playwright LetPub detail 页 JS 渲染（6s）
    需要 playwright + 已启动 Chrome CDP（端口 9222）
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[WARN] playwright 未装，跳过优先级 3", file=sys.stderr)
        return None

    # 简化版：直接搜索页（detail 页需要 journalid，这里仅占位）
    # 实际 letpub_scraper.py 已内置完整实现
    return None


def fetch_apc(issn: str, proxies: dict | None = None) -> dict:
    """
    三级回退获取 APC
    返回 dict 含 'value', 'source' ('official'|'doaj'|'playwright'|None), 'detail'
    """
    # 优先级 1
    v = fetch_apc_official(issn, proxies)
    if v:
        return {'value': v, 'source': 'official', 'detail': OFFICIAL_APC_PAGES.get(issn)}
    # 优先级 2
    v = fetch_apc_doaj(issn, proxies)
    if v and v.get('has_apc'):
        return {'value': f"${v['max']}", 'source': 'doaj', 'detail': v}
    # 优先级 3
    v = fetch_apc_playwright(issn)
    if v:
        return {'value': v, 'source': 'playwright', 'detail': 'detail page JS'}
    # 兜底
    return {'value': '未确认', 'source': None, 'detail': '三级回退均失败'}


def main():
    ap = argparse.ArgumentParser(
        description='APC 金额三级回退获取',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python3 src/apc_fetcher.py 0008-5472
  python3 src/apc_fetcher.py 0008-5472 1474-760X --no-proxy
        """
    )
    ap.add_argument('issns', nargs='+', help='1+ 个 ISSN 号')
    ap.add_argument('--no-proxy', action='store_true')
    ap.add_argument('--proxy', help='代理 URL（覆盖默认；如 http://127.0.0.1:7890）')
    args = ap.parse_args()
    if args.no_proxy or not args.proxy:
        proxies = {}
    else:
        proxies = {'http': args.proxy, 'https': args.proxy}

    for issn in args.issns:
        result = fetch_apc(issn, proxies=proxies)
        print(f"{issn}: {result['value']:8s}  (source: {result['source']})")


if __name__ == '__main__':
    main()
