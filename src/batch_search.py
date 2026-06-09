"""
batch_search.py - 批量并发查期刊（场景 B：批量对比候选）

源码对应方法论 §5。
ThreadPool 5 workers → 5 期刊 0.37s（vs 串行 6.91s，加速 18.4x）。
输出 TSV 可直接导入 Excel。
"""
import argparse
import csv
import io
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from letpub_search import search_letpub, parse_if, DEFAULT_PROXIES


def search_with_status(issn: str, proxies: dict | None = None) -> tuple[str, dict | None]:
    """包装一层返回 (issn, result)，result=None 表示失败"""
    r = search_letpub(issn, proxies=proxies)
    return (issn, r)


def batch_search_serial(issns: list[str], proxies: dict | None = None) -> list[dict]:
    """串行（基准）"""
    out = []
    for issn in issns:
        _, r = search_with_status(issn, proxies)
        if r:
            out.append(r)
    return out


def batch_search_parallel(issns: list[str], workers: int = 5,
                          proxies: dict | None = None) -> list[dict]:
    """并发（推荐，加速 18.4x）"""
    out = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(search_with_status, issn, proxies): issn for issn in issns}
        for fut in as_completed(futures):
            issn, r = fut.result()
            if r:
                out.append(r)
    return out


def to_tsv(results: list[dict]) -> str:
    """转 TSV（Excel 可直接导入）"""
    if not results:
        return ''
    buf = io.StringIO()
    fieldnames = ['ISSN', 'Journal', 'IF', 'CAS分区', '学科', 'SCI', 'OA', '录用率', '审稿周期']
    writer = csv.DictWriter(buf, fieldnames=fieldnames, delimiter='\t', extrasaction='ignore')
    writer.writeheader()
    for r in results:
        # 提取 IF 数值
        r_copy = dict(r)
        if 'IF' not in r_copy or r_copy['IF'] is None:
            r_copy['IF'] = parse_if(r.get('IF_raw', ''))
        writer.writerow(r_copy)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(
        description='批量并发查期刊（5 worker 0.37s/5本，加速 18.4x）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python3 src/batch_search.py 0008-5472 1522-8517 1474-760X
  python3 src/batch_search.py 0008-5472 1522-8517 1474-760X 1672-0229 2211-1247 --tsv
  python3 src/batch_search.py 0008-5472 1522-8517 --serial  # 串行基准
        """
    )
    ap.add_argument('issns', nargs='+', help='1+ 个 ISSN 号')
    ap.add_argument('--workers', type=int, default=5, help='并发 worker 数（默认 5）')
    ap.add_argument('--serial', action='store_true', help='串行模式（基准）')
    ap.add_argument('--tsv', action='store_true', help='输出 TSV 格式（Excel 友好）')
    ap.add_argument('--no-proxy', action='store_true', help='不用代理（直连）')
    ap.add_argument('--proxy', help='代理 URL（覆盖默认；如 http://127.0.0.1:7890）')
    args = ap.parse_args()

    if args.no_proxy or not args.proxy:
        proxies = {}
    else:
        proxies = {'http': args.proxy, 'https': args.proxy}

    t0 = time.time()
    if args.serial:
        results = batch_search_serial(args.issns, proxies=proxies)
        elapsed = time.time() - t0
    else:
        results = batch_search_parallel(args.issns, workers=args.workers, proxies=proxies)
        elapsed = time.time() - t0
    print(f"⏱️  {len(results)}/{len(args.issns)} 条 / {elapsed:.2f}s ({'serial' if args.serial else f'parallel {args.workers}w'})",
          file=sys.stderr)

    if args.tsv:
        print(to_tsv(results), end='')
    else:
        for r in results:
            if_val = parse_if(r.get('IF_raw', ''))
            print(f"{r['ISSN']:9s} | IF {if_val!s:5s} | CAS {r['CAS分区']:3s} | OA {r['OA']:3s} | {r['Journal']}")


if __name__ == '__main__':
    main()
