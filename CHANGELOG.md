# Changelog

## v1.0 (2026-06-09) — 沉淀为独立项目

### 从方法论文档到可执行工具集
- 原文档：`Mac_CC_LetPub爬虫工具完整方法论与场景选择指南_v1.0.md`（22KB 方法论）
- 新项目：4 个 Python 脚本 + 6 个文档 + 5 个测试 + demo 脚本

### 4 个核心脚本
- `src/letpub_search.py` — 场景 A：单刊查询（0.99s/本）
- `src/batch_search.py` — 场景 B：批量并发（0.64s/5本，4.1x 加速）
- `src/apc_fetcher.py` — 场景 C：APC 三级回退（0.5-6s）
- `src/jif_verify.py` — 场景 D：IF 三源交叉验证

### 性能实测（2026-06-09 WSL 直连）
- 单刊查询：0.99s ✅
- 5 刊串行：2.65s
- 5 刊并发：0.64s（加速 4.1x）

### 14 工具对比结论（来自方法论）
- **采用**：requests + BeautifulSoup（0.99s）
- **不采用**：Playwright/Selenium（浪费 84-93%）
- **不可用**：Puppeteer/Scrapling/Firecrawl（GFW/API/限流）

## v0.x — 方法论阶段

- 2026-05-28: Mac_CC_LetPub爬虫工具完整方法论与场景选择指南_v1.0.md（22KB）
- 2026-05-15: Mac_CC_5爬虫工具实测对比
- 2026-05-10: Mac_CC_爬虫工具最终对比与APC解决方案
- 2026-05-05: Mac_CC_Top10爬虫工具基准测试
- 2026-04-28: Mac_CC_LetPub全字段提取指南
