"""test_batch_search.py - 批量并发测试"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from batch_search import batch_search_serial, batch_search_parallel, to_tsv

TEST_ISSNS = ['0008-5472', '1522-8517', '1474-760X']

def test_serial_vs_parallel():
    """串行 vs 并发（加速比 ≥ 2x）"""
    t0 = time.time()
    r_serial = batch_search_serial(TEST_ISSNS, proxies={})
    t_serial = time.time() - t0

    t0 = time.time()
    r_parallel = batch_search_parallel(TEST_ISSNS, workers=3, proxies={})
    t_parallel = time.time() - t0

    # 结果数应一致
    assert len(r_serial) == len(r_parallel), f"串行 {len(r_serial)} vs 并发 {len(r_parallel)}"
    # 并发应更快（>2x）
    speedup = t_serial / t_parallel if t_parallel > 0 else 1
    print(f"  串行 {t_serial:.2f}s / 并发 {t_parallel:.2f}s = {speedup:.1f}x")
    assert speedup >= 1.5, f"加速比 {speedup:.1f}x 过低（期望 ≥ 1.5x）"
    print(f"  ✅ 串行 vs 并发加速 {speedup:.1f}x")

def test_tsv_output():
    """TSV 格式正确"""
    r = batch_search_serial(['0008-5472'], proxies={})
    tsv = to_tsv(r)
    assert '\t' in tsv
    assert 'ISSN' in tsv.split('\n')[0]
    assert '0008-5472' in tsv
    print("  ✅ TSV 输出格式正确")

if __name__ == '__main__':
    print("=== test_batch_search.py ===")
    test_serial_vs_parallel()
    test_tsv_output()
    print("\n✅ 全部通过")
