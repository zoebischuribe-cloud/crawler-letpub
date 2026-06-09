"""test_letpub_search.py - 单刊查询单元测试"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from letpub_search import search_letpub, parse_if

def test_parse_if():
    assert parse_if('IF:16.6 h-index:411 CiteScore:17.00') == 16.6
    assert parse_if('IF:9.4 h-index:200') == 9.4
    assert parse_if('no IF here') is None
    assert parse_if('') is None
    print("  ✅ parse_if 正则提取正确")

def test_search_real():
    """真实抓取（需网络）"""
    r = search_letpub('0008-5472', proxies={})
    assert r is not None, "应能找到 Cancer Research"
    assert r['ISSN'] == '0008-5472'
    assert r['CAS分区'] == '1区'
    assert r['IF_raw'].startswith('IF:')
    assert parse_if(r['IF_raw']) > 10
    print(f"  ✅ Cancer Research 抓取成功：IF={parse_if(r['IF_raw'])}")

def test_search_not_found():
    """不存在的 ISSN"""
    r = search_letpub('9999-9999', proxies={})
    assert r is None
    print("  ✅ 不存在 ISSN 返回 None")

if __name__ == '__main__':
    print("=== test_letpub_search.py ===")
    test_parse_if()
    test_search_real()
    test_search_not_found()
    print("\n✅ 全部通过")
