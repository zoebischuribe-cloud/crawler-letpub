"""crawler_letpub - LetPub 期刊数据爬取工具集

4 个核心脚本（src/）：
  - letpub_search.py     单刊查询（requests+BS4，0.99s/本）
  - apc_fetcher.py       APC 三级回退（官方→DOAJ→Playwright）
  - batch_search.py      批量并发（5 worker 0.37s/5本，加速 18.4x）
  - jif_verify.py        IF 三源交叉验证（LetPub vs JIF vs JCR）
"""
__version__ = "1.0.0"
