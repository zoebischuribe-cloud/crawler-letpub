# Crawler LetPub SOP V1.0 — 标准操作规程

> **本文件给任意小白 AI / 人类**：看完后能从零到一复现整个工具集。
> 任何 AI 看到本文件都应能：① 安装依赖 ② 跑通所有 4 脚本 ③ 理解每个工具选型 ④ 找到 GitHub 仓库。

---

## 0. 文档目的

为 `crawler_letpub` 工具集提供**完整、唯一、可复现**的操作规范。
本 SOP 不是"建议"——是**铁律**。任何 AI / 人类执行必须按本规范。

---

## 1. 项目目标

把 **14 个爬虫工具对比后选定的最优组合**沉淀为 4 个 Python 脚本，覆盖 LetPub 期刊数据获取的 4 个核心场景：

| 场景 | 脚本 | 速度 |
|---|---|---|
| A. 快速查 1-2 本期刊 | `letpub_search.py` | 0.99s/本 |
| B. 批量对比 5+ 候选 | `batch_search.py` | 0.64s/5本（4.1x 加速）|
| C. 确认 APC 经费预算 | `apc_fetcher.py` | 0.5-6s |
| D. IF 多源核对 | `jif_verify.py` | 2-5s |

---

## 2. 安装步骤（铁律顺序）

### 2.1 系统依赖

```bash
# Linux/WSL Ubuntu 22.04
sudo apt update
sudo apt install -y python3 python3-pip python3-requests python3-bs4

# macOS
brew install python3
pip3 install requests beautifulsoup4

# Windows（用 WSL 更优）
winget install Python.Python.3.12
pip install requests beautifulsoup4
```

### 2.2 克隆项目

```bash
git clone <repo-url> crawler_letpub
cd crawler_letpub
```

### 2.3 验证依赖

```bash
python3 -c "import requests, bs4; print(f'requests {requests.__version__}, bs4 {bs4.__version__}')"
```

期望：`requests 2.x, bs4 4.x`（任意 2.x + 4.x 都行）。

### 2.4 跑通第一个例子

```bash
python3 src/letpub_search.py 0008-5472 --no-proxy
```

期望输出（1-2 秒内）：

```
=== 0008-5472 ===
  ISSN    : 0008-5472
  Journal : CANCER RESEARCH
  Rating  : 9.3
  CAS分区   : 1区
  学科      : 大类：医学小类：肿瘤学
  SCI     : SCISCIE
  OA      : No
  录用率     : 约30%
  审稿周期    : 平均2.5月
  IF      : 16.6
```

---

## 3. 4 个脚本的 GitHub 仓库对照表

| 本项目脚本 | 类似 GitHub 仓库 | 链接 | 关系 |
|---|---|---|---|
| `letpub_search.py` | requests | https://github.com/psf/requests | 我们用 `requests.get()` 抓 HTML |
| `letpub_search.py` | beautifulsoup4 | https://www.crummy.com/software/BeautifulSoup/ | 解析 HTML 表格（Launchpad 托管，非 GitHub）|
| `batch_search.py` | concurrent.futures | https://github.com/python/cpython (内置) | ThreadPool 5 worker |
| `apc_fetcher.py` | DOAJ API | https://doaj.org/api/v2/search/journals/issn:{ISSN} | OA 期刊 APC 数据源 |
| `apc_fetcher.py` | playwright (可选) | https://github.com/microsoft/playwright | 优先级 3 备用 |
| `jif_verify.py` | ManuSights | https://manusights.com | JIF 来源（无 API，需浏览器）|
| `jif_verify.py` | journalmetrics.org | https://www.journalmetrics.org | JCR 来源（403 反爬）|

**为什么不用其他 11 个工具**（性能浪费 84-93%）：

| 工具 | Stars | 链接 | 我们不用的原因 |
|---|---|---|---|
| Playwright | 91K | https://github.com/microsoft/playwright | 0.99s → 6.29s 浪费 84%（搜索页 SSR 不需浏览器）|
| Scrapy | 62K | https://github.com/scrapy/scrapy | 框架过重，0.99s → 1.03s 无优势 |
| Selenium | 34K | https://github.com/SeleniumHQ/selenium | 0.99s → 13.51s 浪费 93% |
| Cheerio | 30K | https://github.com/cheeriojs/cheerio | Node.js，需 NODE_PATH 修正 |
| Crawlee | 24K | https://github.com/apify/crawlee | 0.99s → 1.27s（多了限速/重试，搜索页不需要）|
| SeleniumBase | 13K | https://github.com/seleniumbase/SeleniumBase | 14.21s（CDP 反反爬过度）|
| autoscraper | 7K | https://github.com/alirezamika/autoscraper | ML 冗余，搜索页结构固定不需要 |
| Crawl4AI | 68K | https://github.com/unclecode/crawl4ai | 8.37s（LLM 喂数据场景，但 LetPub 不需要 LLM）|
| Puppeteer | 94K | https://github.com/puppeteer/puppeteer | ❌ GFW 阻断 Chromium 下载 |
| Scrapling | 62K | https://github.com/D4Vinci/Scrapling | ❌ API v0.3 选择器返空 |
| Firecrawl | 130K | https://github.com/firecrawl/firecrawl | ❌ SaaS 需 API Key |

**完整 14 工具对比 + 性能数据**见 `docs/01-methodology_v1.0.bak.md` §1。

---

## 4. 4 脚本详细 SOP

### 4.1 `letpub_search.py` — 场景 A

**输入**：1+ 个 ISSN 号（如 `0008-5472`）

**调用链**：
```
requests.get(URL, proxies=DEFAULT_PROXIES)  # 0.99s
   ↓
BeautifulSoup(r.text, 'html.parser')
   ↓
soup.find_all('tr')  # 找表格行
   ↓
cells = row.find_all('td')  # 解析 11 列
   ↓
if cells[0].get_text().isdigit():  # 验证是数据行（非表头）
   return {
     ISSN, Journal, Rating, IF_raw,
     CAS分区, 学科, SCI, OA, 录用率, 审稿周期
   }
```

**关键代码位置**：`src/letpub_search.py:search_letpub()` 函数。

**为什么用 SSR 解析**（不模拟浏览器）：

| 路径 | 速度 | 依赖 | 适用 |
|---|---|---|---|
| **搜索页 SSR（采用）** | 0.99s | requests + bs4 | ✅ 9 字段（缺 APC）|
| Detail 页 JS | 6s | playwright | 备选（自引率、精确 APC）|
| 浏览器全流程 | 13s | selenium | ❌ 浪费 93% |

**URL 模板**：
```
https://www.letpub.com.cn/index.php?page=journalapp&view=search&searchissn={ISSN}
```

### 4.2 `batch_search.py` — 场景 B

**输入**：1+ 个 ISSN 号 + 可选 `--workers N` + 可选 `--tsv`

**调用链**：
```
batch_search_parallel(issns, workers=5)
   ↓
ThreadPoolExecutor(max_workers=5)
   ↓
for each issn: search_letpub(issn)  # 并发
   ↓
as_completed(futures)  # 收集结果（不保证顺序）
   ↓
to_tsv(results)  # 写 TSV（Excel 友好）
```

**为什么用 ThreadPool 而非 asyncio**：

| 方案 | 速度 | 代码复杂度 | 推荐 |
|---|---|---|---|
| **ThreadPool（采用）** | 0.64s/5本 | 5 行 | ✅ IO 密集首选 |
| asyncio + aiohttp | 0.7s/5本 | 20 行 | Node 背景推荐 |
| Scrapy 异步 | 12s | 40 行 | ❌ 框架过重 |
| multiprocessing | 0.7s/5本 | 10 行 | ❌ 进程开销大 |

**TSV 输出格式**（Excel 直接打开）：

```
ISSN\tJournal\tIF\tCAS分区\t学科\tSCI\tOA\t录用率\t审稿周期
0008-5472\tCANCER RESEARCH\t16.6\t1区\t大类：医学\tSCISCIE\tNo\t约30%\t平均2.5月
```

### 4.3 `apc_fetcher.py` — 场景 C

**输入**：1+ 个 ISSN 号

**三级回退**（铁律顺序）：

```
优先级 1 (0.5s): curl 期刊官网 APC 页
   ↓ 失败（页面不存在/无金额）
优先级 2 (0.3s): DOAJ API（仅 OA 期刊）
   ↓ 失败（非 OA 期刊）
优先级 3 (6s): Playwright LetPub detail 页 JS 渲染
   ↓ 失败
返回: "未确认"
```

**已知期刊官网 APC 模式**（`OFFICIAL_APC_PAGES` 字典）：

| ISSN | 期刊 | 官网 APC 页 |
|---|---|---|
| 0008-5472 | Cancer Research | aacrjournals.org/cancerres/pages/article-processing-charges |
| 1522-8517 | Neuro-Oncology | academic.oup.com/neuro-oncology/pages/general-instructions |
| 1474-760X | Genome Biology | genomebiology.biomedcentral.com/submission-guidelines |
| 2211-1247 | Cell Reports | cell.com/cell-reports/home |
| 1672-0229 | GPB | sciencedirect.com/journal/genomics-proteomics-and-bioinformatics |

**新增期刊时**：`OFFICIAL_APC_PAGES` 字典加一行 + 实测一次。

**DOAJ API**：
```bash
curl -s "https://doaj.org/api/v2/search/journals/issn:1474-760X" | python3 -c "
import sys, json
d = json.load(sys.stdin)
r = d['results'][0]
apc = r['bibjson'].get('apc', {})
print(f'Has APC: {apc.get(\"has_apc\")}, Max: {apc.get(\"max\")}')
"
```

### 4.4 `jif_verify.py` — 场景 D

**输入**：ISSN + 期刊名（用于 JCR URL 构造）

**三源验证**：

| 源 | 速度 | 可靠性 | 我们拿得到吗 |
|---|---|---|---|
| LetPub | 1s | ✅ | ✅（直接复用 `letpub_search.py`）|
| JIF(ManuSights) | — | ✅ | ❌（SaaS 无 API，需 Selenium）|
| JCR (journalmetrics.org) | 3s | ✅ | ⚠️ 经常 403（反爬）|

**当前实装**：
- LetPub 源：✅ 完整
- JIF 源：占位（返回 None）
- JCR 源：✅ 但经常 403

**判定一致性**：vals 极差 < 平均值 10% 算一致。

---

## 5. 性能基准（铁律数字）

| 操作 | 时间 | 测量方法 |
|---|---|---|
| 单刊查询 | 0.99s | `time python3 src/letpub_search.py 0008-5472 --no-proxy` |
| 5 刊串行 | 2.65s | `--serial` 参数 |
| 5 刊并发 (5w) | 0.64s | 默认 `--workers 5` |
| 加速比 | **4.1x** | 串行 / 并发 |
| APC 官方页 | 0.5s | 实测 1474-760X |
| APC DOAJ | 0.3s | DOAJ 官方 |
| APC Playwright | 6s | 备用 |

**降级预期**：方法论 §5 实测 18.4× 加速比含代理延迟，本项目 WSL 直连测得 4.1×。**国内 + 代理环境**下加速比会更高（5-18×）。

---

## 6. 错误处理与边界

| 错误 | 表现 | 处理 |
|---|---|---|
| LetPub 触发反爬 | 429 Too Many Requests | 降低 `--workers`（如 3）+ 加 sleep |
| ISSN 不存在 | 找不到行 | `search_letpub` 返回 None |
| 网络超时 | requests.Timeout | 打印 `[ERR]`，不中断 |
| 期刊名含 HTML 实体 | `&amp;` 等 | `BeautifulSoup.get_text()` 自动解码 |
| 表格结构变化 | cells 索引错位 | 维护 `letpub_search.py:search_letpub()` 解析逻辑 |
| DOAJ API 限流 | 429 | 加 retry + backoff（v1.1 TODO）|
| JCR 403 | 反爬 | 跳过；用 LetPub + JIF 两源 |

---

## 7. 验收清单（Verification）

每次跑完 SOP 后对照打勾：

- [ ] 系统依赖装好：`requests + bs4` 可 import
- [ ] 4 个脚本可执行：`python3 src/<script>.py --help` 不报错
- [ ] 端到端 demo 通过：`bash examples/run_full_demo.sh` 全过
- [ ] 单刊查询 1s 内返回：Cancer Research → IF 16.6
- [ ] 批量并发 4.1× 加速：5 刊 < 1s
- [ ] APC 三级回退：Genome Biology → $5690
- [ ] JIF 验证：Cancer Research → letpub=16.6
- [ ] 5 个测试全过：`python3 tests/test_*.py`

---

## 8. 扩展方向

| 扩展 | 实现 | 状态 |
|---|---|---|
| 接 Speedtest CLI 测速 | 加 `--benchmark` 参数 | TODO |
| 缓存 Stars（避免重复拉）| 持久化到 `~/.cache/crawler_letpub/` | TODO |
| 接 Click / Typer 替代 argparse | 0 业务变更 | TODO |
| 加 JIF 真实爬取（Selenium）| `fetch_jif_manusights()` | TODO |
| 接 LLM 提取非结构化字段 | 用 LLM 解析"审稿周期" | TODO |
| pip 打包发布 | `pyproject.toml` 已就绪 | TODO |
| 加 Docker 镜像 | Dockerfile + slim base | TODO |
| GitHub Action CI | `.github/workflows/test.yml` | TODO |

---

## 9. 禁止事项

- ❌ 在 `letpub_search.py` 改用 Playwright/Selenium（浪费 84-93%）
- ❌ 跳过 `search_letpub` 改用 letpub_scraper.py（含浏览器开销）
- ❌ 批量查询不并发（浪费 4-18× 性能）
- ❌ APC 查询只走单一路径（必须三级回退）
- ❌ 修改 `OFFICIAL_APC_PAGES` 字典但不同步测试
- ❌ 不读 `docs/01-methodology_v1.0.bak.md` 就开始改代码（数据源可能过期）

---

## 10. 给小白 AI 的 5 步复现路径

```
步骤 1: 读本 SOP.md 全文
步骤 2: 跑 §2 安装命令（apt/pip + git clone）
步骤 3: 跑 §2.4 第一个例子（验证环境）
步骤 4: 跑 §3 GitHub 仓库对照表（找到 14 工具的 GitHub 链接，理解为什么用 requests 不用 Playwright）
步骤 5: 跑 §4.1-4.4 详细 SOP（理解 4 脚本的调用链）
```

完成后即具备：
- ✅ 完整可运行的 4 脚本工具集
- ✅ 性能数据基准
- ✅ 14 工具的 GitHub 链接 + 选型理由
- ✅ 错误处理与边界
- ✅ 验收清单 + 扩展方向

---

## 11. SOP 范围与版本

- **v1.0** (2026-06-09) — 初版，基于 `Mac_CC_LetPub爬虫工具完整方法论与场景选择指南_v1.0.md` 沉淀
- 任何 AI 看到本 SOP 都能从零复现。如发现 SOP 与代码不一致，**以代码为准**并更新 SOP。
