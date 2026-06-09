"""
jif_verify.py - JIF 交叉验证（场景 D：IF 多源核对）

源码对应方法论 §8。
LetPub vs JIF(ManuSights) vs JCR 三源对照。
"""
import argparse
import json
import sys
from typing import Optional
import requests


# 默认无代理；需代理时传 --proxy 或设 HTTPS_PROXY 环境变量
DEFAULT_PROXIES: dict = {}


def fetch_letpub_if(issn: str, proxies: dict | None = None) -> Optional[float]:
    """从 LetPub 搜索页拿 IF"""
    from letpub_search import search_letpub, parse_if
    r = search_letpub(issn, proxies=proxies)
    if not r:
        return None
    return parse_if(r.get('IF_raw', ''))


def fetch_jif_manusights(journal_name: str, proxies: dict | None = None) -> Optional[float]:
    """
    JIF(ManuSights) 抓取（需手动访问，因 ManuSights 是 SaaS，无公开 API）
    实际生产建议用 Selenium；此处提供 API 形态占位
    """
    # ManuSights 无 REST API，需浏览器访问
    # 简化：返回 None 提示用户手动验证
    return None


def fetch_jcr_if(journal_name: str, proxies: dict | None = None) -> Optional[float]:
    """JCR (journalmetrics.org) 抓取"""
    url = f'https://www.journalmetrics.org/journal/{journal_name.lower().replace(" ", "-")}'
    px = proxies or DEFAULT_PROXIES
    try:
        r = requests.get(url, proxies=px, timeout=15)
        r.raise_for_status()
        # 正则提取 IF
        import re
        m = re.search(r'Impact Factor[:\s]*([\d.]+)', r.text)
        if m:
            return float(m.group(1))
    except requests.RequestException as e:
        print(f"[WARN] JCR 失败: {e}", file=sys.stderr)
    return None


def cross_verify_if(issn: str, journal_name: str,
                    proxies: dict | None = None) -> dict:
    """
    三源 IF 交叉验证
    返回 dict 含 letpub / jif / jcr 三个值与一致性
    """
    letpub_if = fetch_letpub_if(issn, proxies)
    jif = fetch_jif_manusights(journal_name, proxies)  # 需 Selenium，留空
    jcr = fetch_jcr_if(journal_name, proxies)

    result = {
        'issn': issn,
        'journal': journal_name,
        'letpub': letpub_if,
        'jif_manusights': jif,
        'jcr': jcr,
        'consensus': None,
    }

    # 计算一致性
    vals = [v for v in [letpub_if, jif, jcr] if v is not None]
    if len(vals) >= 2:
        # 差异 < 10% 算一致
        spread = max(vals) - min(vals)
        avg = sum(vals) / len(vals)
        result['consensus'] = '✅' if (spread / avg) < 0.1 else f'⚠️ spread={spread:.1f}'

    return result


def main():
    ap = argparse.ArgumentParser(
        description='IF 三源交叉验证（LetPub vs JIF vs JCR）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python3 src/jif_verify.py 0008-5472 "Cancer Research"
  python3 src/jif_verify.py 1474-760X "Genome Biology" --no-proxy
        """
    )
    ap.add_argument('issn', help='ISSN 号')
    ap.add_argument('journal', help='期刊名（用于 JCR 查询）')
    ap.add_argument('--no-proxy', action='store_true')
    ap.add_argument('--proxy', help='代理 URL（覆盖默认；如 http://127.0.0.1:7890）')
    args = ap.parse_args()
    if args.no_proxy or not args.proxy:
        proxies = {}
    else:
        proxies = {'http': args.proxy, 'https': args.proxy}

    r = cross_verify_if(args.issn, args.journal, proxies=proxies)
    print(json.dumps(r, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
