"""
letpub_search.py - LetPub 搜索页爬取（场景 A：快速查 1-2 本期刊）

源码对应方法论 §3.1。
LetPub 搜索页是 SSR（Server-Side Rendering），HTML 直接包含表格数据，
完全不需要浏览器。requests + BeautifulSoup 0.99s 拿全部核心字段。
"""
import argparse
import re
import sys
from typing import Optional
import requests
from bs4 import BeautifulSoup


# 默认代理：留空 = 直连。需代理时：
#   1. 在 main() 传 --proxy 127.0.0.1:7890
#   2. 或环境变量 HTTPS_PROXY=http://127.0.0.1:7890
DEFAULT_PROXIES: dict = {}


def search_letpub(issn: str,
                  proxies: dict | None = None,
                  timeout: int = 15) -> Optional[dict]:
    """
    查 1 本期刊的核心字段

    :param issn: ISSN 号（如 0008-5472）
    :param proxies: 代理字典，默认 None → 用 DEFAULT_PROXIES
    :param timeout: 请求超时（秒）
    :return: dict 含 ISSN/Journal/Rating/IF/CAS分区/学科/SCI/OA/录用率/审稿周期；
             失败返回 None
    """
    url = f'https://www.letpub.com.cn/index.php?page=journalapp&view=search&searchissn={issn}'
    px = proxies if proxies is not None else DEFAULT_PROXIES
    try:
        r = requests.get(url, proxies=px, timeout=timeout)
        r.raise_for_status()
    except requests.RequestException as e:
        print(f"[ERR] {issn}: {e}", file=sys.stderr)
        return None

    soup = BeautifulSoup(r.text, 'html.parser')
    for row in soup.find_all('tr'):
        cells = row.find_all('td')
        if len(cells) >= 10 and cells[0].get_text(strip=True).replace('-', '').isdigit():
            # 期刊名: 优先取 cells[1] 内的 <a> 标签文本（更干净），否则 get_text
            journal_cell = cells[1]
            journal_link = journal_cell.find('a')
            journal = journal_link.get_text(strip=True) if journal_link else journal_cell.get_text(strip=True)
            return {
                'ISSN': cells[0].get_text(strip=True),
                'Journal': journal,
                'Rating': cells[2].get_text(strip=True),
                'IF_raw': cells[3].get_text(strip=True),
                'CAS分区': cells[4].get_text(strip=True),
                '学科': cells[5].get_text(strip=True),
                'SCI': cells[6].get_text(strip=True),
                'OA': cells[7].get_text(strip=True),
                '录用率': cells[8].get_text(strip=True),
                '审稿周期': cells[9].get_text(strip=True),
            }
    return None


def parse_if(if_raw: str) -> Optional[float]:
    """从 IF 字段提取数字（IF:16.6 h-index:411 CiteScore:17.00 → 16.6）"""
    m = re.search(r'IF:\s*([\d.]+)', if_raw)
    return float(m.group(1)) if m else None


def main():
    ap = argparse.ArgumentParser(
        description='LetPub 搜索页爬取（SSR 1s 拿核心字段）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python3 src/letpub_search.py 0008-5472
  python3 src/letpub_search.py 0008-5472 1522-8517 1474-760X
  python3 src/letpub_search.py 0008-5472 --no-proxy
        """
    )
    ap.add_argument('issns', nargs='+', help='1+ 个 ISSN 号')
    ap.add_argument('--no-proxy', action='store_true', help='不用代理（直连）')
    ap.add_argument('--proxy', help='代理 URL（覆盖默认；如 http://127.0.0.1:7890）')
    ap.add_argument('--timeout', type=int, default=15, help='请求超时（秒）')
    args = ap.parse_args()

    if args.no_proxy or not args.proxy:
        proxies = {}
    else:
        proxies = {'http': args.proxy, 'https': args.proxy}

    for issn in args.issns:
        result = search_letpub(issn, proxies=proxies, timeout=args.timeout)
        if result:
            if_val = parse_if(result['IF_raw'])
            result['IF'] = if_val
            # 漂亮打印
            print(f"=== {issn} ===")
            for k, v in result.items():
                if k != 'IF_raw':
                    print(f"  {k:8s}: {v}")
        else:
            print(f"❌ {issn}: 未找到")


if __name__ == '__main__':
    main()
