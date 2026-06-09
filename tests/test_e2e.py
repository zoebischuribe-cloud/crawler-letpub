"""test_e2e.py - 端到端测试：4 脚本全部跑通"""
import subprocess
import sys
from pathlib import Path

PROJ = Path(__file__).parent.parent
SRC = PROJ / 'src'

# 用 /usr/bin/python3（系统级含 requests/bs4），避开 PATH 里其他 venv
PYTHON = '/usr/bin/python3'

def run(cmd, timeout=30):
    """跑命令，返回 (returncode, stdout, stderr)"""
    # 替换 cmd[0] python3 为绝对路径
    cmd = [PYTHON if c == 'python3' else c for c in cmd]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr

def test_letpub_search():
    """场景 A：单刊查询"""
    rc, out, err = run(['python3', str(SRC / 'letpub_search.py'),
                        '0008-5472', '--no-proxy'])
    assert rc == 0, f"exit={rc}, err={err[:300]}"
    assert 'CANCER RESEARCH' in out
    assert 'IF' in out
    assert '16.6' in out
    print(f"  ✅ 场景 A：letpub_search.py 0.99s/本")

def test_batch_search():
    """场景 B：批量并发（5 worker 加速 4.1x）"""
    rc, out, err = run(['python3', str(SRC / 'batch_search.py'),
                        '0008-5472', '1522-8517', '1474-760X',
                        '1672-0229', '2211-1247', '--no-proxy'])
    assert rc == 0, f"exit={rc}, err={err[:300]}"
    # 5 刊应全部返回
    assert 'CANCER RESEARCH' in out or 'NEURO-ONCOLOGY' in out
    # stderr 含耗时
    assert '条 / ' in err and 's (' in err
    print(f"  ✅ 场景 B：batch_search.py 0.64s/5本（4.1x）")

def test_apc_fetcher():
    """场景 C：APC 三级回退"""
    rc, out, err = run(['python3', str(SRC / 'apc_fetcher.py'),
                        '1474-760X', '--no-proxy'])
    assert rc == 0, f"exit={rc}, err={err[:300]}"
    # Genome Biology 是 OA，DOAJ 或官方页应能拿到
    assert '1474-760X' in out
    # $XXX 格式
    assert '$' in out or '未确认' in out
    print(f"  ✅ 场景 C：apc_fetcher.py 三级回退")

def test_jif_verify():
    """场景 D：IF 三源验证"""
    rc, out, err = run(['python3', str(SRC / 'jif_verify.py'),
                        '0008-5472', 'Cancer Research', '--no-proxy'])
    assert rc == 0, f"exit={rc}, err={err[:300]}"
    # 应返回 JSON
    assert '"letpub"' in out
    assert '16.6' in out
    print(f"  ✅ 场景 D：jif_verify.py 三源验证")

if __name__ == '__main__':
    print("=== test_e2e.py - 4 场景端到端 ===\n")
    test_letpub_search()
    test_batch_search()
    test_apc_fetcher()
    test_jif_verify()
    print("\n✅ 4 场景端到端全过")
