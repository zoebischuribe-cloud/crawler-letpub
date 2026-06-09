"""test_jif_verify.py - IF 三源验证测试（mock 模式）"""
import sys
import json
from pathlib import Path
from unittest.mock import patch, MagicMock
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import jif_verify

def test_consensus_match():
    """LetPub + JCR 一致"""
    with patch.object(jif_verify, 'fetch_letpub_if', return_value=16.6), \
         patch.object(jif_verify, 'fetch_jcr_if', return_value=16.6):
        r = jif_verify.cross_verify_if('0008-5472', 'cancer-research', proxies={})
        assert r['letpub'] == 16.6
        assert r['jcr'] == 16.6
        assert r['consensus'] == '✅'
    print("  ✅ LetPub + JCR = 16.6 (一致 ✅)")

def test_consensus_spread():
    """LetPub + JCR 差异大 → spread warning"""
    with patch.object(jif_verify, 'fetch_letpub_if', return_value=10.0), \
         patch.object(jif_verify, 'fetch_jcr_if', return_value=15.0):
        r = jif_verify.cross_verify_if('0008-5472', 'cancer-research', proxies={})
        assert r['consensus'] == '⚠️ spread=5.0'
    print("  ✅ 差异 5.0 → spread warning")

def test_consensus_single_source():
    """只有 LetPub → consensus=None"""
    with patch.object(jif_verify, 'fetch_letpub_if', return_value=16.6), \
         patch.object(jif_verify, 'fetch_jcr_if', return_value=None):
        r = jif_verify.cross_verify_if('0008-5472', 'cancer-research', proxies={})
        assert r['consensus'] is None
    print("  ✅ 单源 → consensus=None")

if __name__ == '__main__':
    print("=== test_jif_verify.py ===")
    test_consensus_match()
    test_consensus_spread()
    test_consensus_single_source()
    print("\n✅ 全部通过")
