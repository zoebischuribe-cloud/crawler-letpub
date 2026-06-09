"""test_apc_fetcher.py - APC 三级回退测试（mock 模式）"""
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

import apc_fetcher

def test_priority1_official_success():
    """优先级 1：官网页成功"""
    fake_response = MagicMock()
    fake_response.text = 'Article processing charge: $2,900 USD'
    fake_response.raise_for_status = lambda: None

    with patch.object(apc_fetcher.requests, 'get', return_value=fake_response):
        r = apc_fetcher.fetch_apc('0008-5472', proxies={})
        assert r['value'] == '$2,900'
        assert r['source'] == 'official'
    print("  ✅ 优先级 1：官方页 $2,900")

def test_priority_all_fail():
    """三级全失败 → '未确认'"""
    fake_response = MagicMock()
    fake_response.text = 'no dollar amounts here'
    fake_response.json.return_value = {'results': []}
    fake_response.raise_for_status = lambda: None

    with patch.object(apc_fetcher.requests, 'get', return_value=fake_response):
        r = apc_fetcher.fetch_apc('unknown-issn', proxies={})
        assert r['value'] == '未确认'
        assert r['source'] is None
    print("  ✅ 三级全失败 → '未确认'")

if __name__ == '__main__':
    print("=== test_apc_fetcher.py ===")
    test_priority1_official_success()
    test_priority_all_fail()
    print("\n✅ 全部通过")
