README.md — 完整中文版（含小白 AI 复现路径）
README_EN.md — 英文版（待补）
docs/
  01-methodology_v1.0.bak.md — 原方法论（22KB，备份保留）
  02-architecture.md — 4 脚本架构 + 数据流
  03-cli-reference.md — CLI 参数参考
  04-discrepancies.md — 实测数据与方法论 §3.3 差异记录
src/
  __init__.py
  letpub_search.py — 单刊查询（场景 A，0.99s）
  apc_fetcher.py — APC 三级回退（场景 C，0.5-6s）
  batch_search.py — 批量并发（场景 B，0.64s/5刊 加速 4.1x）
  jif_verify.py — IF 三源交叉验证（场景 D）
tests/
  test_letpub_search.py — 单刊查询测试（含 mock + 真实）
  test_batch_search.py — 批量串/并测试
  test_apc_fetcher.py — APC 三级回退 mock
  test_jif_verify.py — IF 三源 mock
  test_e2e.py — 端到端 4 脚本跑通
examples/
  input/ — 示例输入
  output/ — 示例输出
  run_full_demo.sh — 4 脚本端到端演示
.github/workflows/test.yml — CI
requirements.txt — 依赖
setup.py + pyproject.toml — pip 打包
.gitignore
LICENSE
CHANGELOG.md
MANIFEST.in
