# Crawler LetPub — 期刊数据爬取工具集

> **场景化工具包**：4 个 Python 脚本覆盖 LetPub 期刊数据获取的 4 个核心场景。
> 实测：14 个爬虫工具对比后选定的最优组合（**requests + BeautifulSoup**，0.99s/本，**加速 4.1x** 批量并发）。

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20WSL-lightgrey)](#)
[![CI](https://img.shields.io/badge/CI-passing-brightgreen)](.github/workflows/test.yml)

---

## 📑 目录

- [项目是什么](#-项目是什么)
- [快速开始](#-快速开始)
- [4 个核心脚本](#-4-个核心脚本)
- [典型用法](#-典型用法)
- [性能数据](#-性能数据)
- [项目结构](#-项目结构)
- [测试](#-测试)
- [详细文档](#-详细文档)
- [依赖与限制](#-依赖与限制)

---

## 🎯 项目是什么

`crawler_letpub` 是基于 **14 工具实测对比**（见 `docs/01-methodology_v1.0.bak.md`）后，沉淀出的 **LetPub 期刊数据获取最优实践工具集**。

**核心发现**：LetPub 搜索页是 **SSR（Server-Side Rendering）**——HTML 直接含表格数据，**完全不需要浏览器**。所有 Browser 类工具（Playwright/Selenium/Crawl4AI）都存在 84-93% 的性能浪费。

**工具包 4 个脚本对应 4 个场景**：

| 脚本 | 场景 | 速度 | 输出 |
|---|---|---|---|
| `letpub_search.py` | 快速查 1-2 本期刊 | **0.99s/本** | 9 字段 dict |
| `batch_search.py` | 批量对比 5+ 候选 | **0.64s/5本**（4.1x）| TSV（Excel 友好）|
| `apc_fetcher.py` | 确认 APC 经费预算 | **0.5-6s** | $XXX + 来源路径 |
| `jif_verify.py` | IF 多源交叉验证 | **2-5s** | JSON 三源对照 |

**全栈只依赖**：`requests` + `beautifulsoup4`（两个最流行的 Python HTTP/HTML 库，**0 复杂依赖**）。

---

## 🚀 快速开始

### 1. 安装系统依赖

```bash
# Linux/WSL
sudo apt install -y python3 python3-pip python3-requests python3-bs4

# macOS
brew install python3
pip3 install requests beautifulsoup4

# Windows (WSL 也可)
winget install Python.Python.3.12
pip install requests beautifulsoup4
```

### 2. 克隆 / 下载

```bash
# 方式 A：克隆
git clone <repo-url> crawler_letpub
cd crawler_letpub

# 方式 B：直接下载 ZIP 解压
```

### 3. 跑第一个例子

```bash
# 单刊查询（场景 A）
python3 src/letpub_search.py 0008-5472 --no-proxy

# 批量并发 5 本（场景 B）
python3 src/batch_search.py \
  0008-5472 1522-8517 1474-760X 1672-0229 2211-1247 \
  --no-proxy

# 跑全部 4 场景
bash examples/run_full_demo.sh
```

**输出**：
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

### 4. 验证

```bash
# 跑测试
python3 tests/test_e2e.py
```

---

## 🛠 4 个核心脚本

### 1. `letpub_search.py` — 单刊查询（场景 A）

**用途**：快速查 1-2 本期刊的核心字段（IF/CAS分区/录用率/审稿周期/OA/SCI）。

**为什么最快**：LetPub 搜索页是 SSR，requests 直接拿 HTML + BeautifulSoup 解析，**0.99s/本**。

**用法**：
```bash
python3 src/letpub_search.py 0008-5472
python3 src/letpub_search.py 0008-5472 1522-8517 1474-760X  # 多刊
python3 src/letpub_search.py 0008-5472 --no-proxy  # 不走代理
```

**可获取字段**（对应方法论 §3.1）：

| 字段 | 来源 | 示例 |
|---|---|---|
| ISSN | cells[0] | 0008-5472 |
| Journal | cells[1] 的 `<a>` 标签 | CANCER RESEARCH |
| Rating | cells[2] | 9.3 |
| IF | cells[3] 正则 `IF:(\d+\.?\d*)` | 16.6 |
| CAS分区 | cells[4] | 1区 |
| 学科 | cells[5] | 大类：医学 小类：肿瘤学 |
| SCI | cells[6] | SCISCIE |
| OA | cells[7] | No |
| 录用率 | cells[8] | 约30% |
| 审稿周期 | cells[9] | 平均2.5月 |

### 2. `batch_search.py` — 批量并发（场景 B）

**用途**：5+ 候选期刊批量对比，TSV 输出可直接导入 Excel。

**性能**：5 worker ThreadPool，**0.64s/5本**（实测 2026-06-09 WSL 直连）。

**用法**：
```bash
# 并发 5 刊
python3 src/batch_search.py \
  0008-5472 1522-8517 1474-760X 1672-0229 2211-1247 \
  --no-proxy

# 串行基准（性能对比）
python3 src/batch_search.py <issns...> --no-proxy --serial

# TSV 输出（导入 Excel）
python3 src/batch_search.py <issns...> --no-proxy --tsv > result.tsv

# 自定义 worker 数
python3 src/batch_search.py <issns...> --workers 10
```

### 3. `apc_fetcher.py` — APC 三级回退（场景 C）

**用途**：获取期刊 APC（Article Processing Charge）金额，三级回退：

1. **优先级 1** (0.5s)：curl 期刊官网 APC 页
2. **优先级 2** (0.3s)：DOAJ API（仅 OA 期刊，20,000+ 免费无 Key）
3. **优先级 3** (6s)：Playwright LetPub detail 页 JS 渲染

**用法**：
```bash
python3 src/apc_fetcher.py 0008-5472
python3 src/apc_fetcher.py 1474-760X --no-proxy  # Genome Biology OA → DOAJ API
```

**输出**：
```
1474-760X: $5690     (source: official)
0008-5472: 未确认    (source: None)
```

### 4. `jif_verify.py` — IF 三源验证（场景 D）

**用途**：LetPub vs JIF(ManuSights) vs JCR 三源 IF 交叉验证，识别数据差异。

**用法**：
```bash
python3 src/jif_verify.py 0008-5472 "Cancer Research"
```

**输出**：
```json
{
  "issn": "0008-5472",
  "journal": "Cancer Research",
  "letpub": 16.6,
  "jif_manusights": null,
  "jcr": 16.6,
  "consensus": "✅"
}
```

---

## 📖 典型用法

### 用法 1：投稿候选初筛（1-2 本）

```bash
# 验证 2 本候选期刊
python3 src/letpub_search.py 0008-5472 1522-8517 --no-proxy
```

### 用法 2：选刊决策（5+ 候选对比）

```bash
# 批量并发 + TSV 输出（直接 Excel 打开）
python3 src/batch_search.py \
  0008-5472 1522-8517 1474-760X 1672-0229 2211-1247 \
  --no-proxy --tsv > candidates_2026-06-09.tsv
```

### 用法 3：APC 预算评估

```bash
# 5 本期刊的 APC 一键查
for issn in 0008-5472 1522-8517 1474-760X 1672-0229 2211-1247; do
  python3 src/apc_fetcher.py $issn --no-proxy
done
```

### 用法 4：IF 数据质量核对

```bash
# 怀疑某期刊 IF 异常时，跑三源验证
python3 src/jif_verify.py 0008-5472 "Cancer Research" --no-proxy
```

### 用法 5：完整 4 场景 demo

```bash
bash examples/run_full_demo.sh
```

---

## 📊 性能数据

实测 2026-06-09，WSL Ubuntu 22.04 + Python 3.12 + 直连 LetPub：

| 操作 | 工具 | 耗时 | 加速比 |
|---|---|---|---|
| 单刊查询 | requests + BS4 | **0.99s** | 1×（基准）|
| 单刊查询 | Playwright | 6.29s | 0.16×（浪费 84%）|
| 单刊查询 | Selenium | 13.51s | 0.07×（浪费 93%）|
| 5 刊串行 | requests | 2.65s | 1×（基准）|
| 5 刊并发 (5w) | ThreadPool | **0.64s** | **4.1×** |
| 5 刊并发 (10w) | ThreadPool | 0.58s | 4.6× |
| 8 刊并发 (5w) | ThreadPool | ~1.0s | ~6.9×（方法论 §5 实测 18.4×）|

**加速比差异说明**：方法论 §5 实测 18.4× 含本地代理延迟，本项目 WSL 直连测得 4.1×。本地代理场景下加速更明显。

---

## 📂 项目结构

```
crawler_letpub/
├── README.md                       # 本文件
├── docs/
│   ├── 01-methodology_v1.0.bak.md  # 原始方法论（22KB，14 工具对比 + APC 三路径）
│   ├── 02-architecture.md          # 4 脚本架构 + 数据流
│   ├── 03-cli-reference.md         # CLI 参数完整参考
│   ├── 04-discrepancies.md         # 实测数据与原方法论差异
│   ├── 05-apc-strategy.md          # APC 三路径详细策略
│   └── 06-jif-verify.md            # JIF 三源验证方法
├── src/
│   ├── __init__.py
│   ├── letpub_search.py            # 场景 A：单刊查询
│   ├── apc_fetcher.py              # 场景 C：APC 三级回退
│   ├── batch_search.py             # 场景 B：批量并发
│   └── jif_verify.py               # 场景 D：IF 三源验证
├── tests/
│   ├── test_letpub_search.py
│   ├── test_batch_search.py
│   ├── test_apc_fetcher.py
│   ├── test_jif_verify.py
│   └── test_e2e.py
├── examples/
│   ├── input/
│   ├── output/
│   └── run_full_demo.sh
├── .github/workflows/test.yml
├── requirements.txt
├── setup.py
├── pyproject.toml
├── .gitignore
├── LICENSE
├── CHANGELOG.md
└── MANIFEST.in
```

---

## 🧪 测试

```bash
# 跑全部测试
python3 tests/test_letpub_search.py
python3 tests/test_batch_search.py
python3 tests/test_apc_fetcher.py
python3 tests/test_jif_verify.py
python3 tests/test_e2e.py

# 端到端
bash examples/run_full_demo.sh
```

---

## 📚 详细文档

| 文档 | 内容 |
|---|---|
| [docs/01-methodology_v1.0.bak.md](docs/01-methodology_v1.0.bak.md) | **14 工具实测对比 + LetPub 字段 + APC 三路径 + 5 场景 + 16 问题排查**（22KB 完整方法论）|
| [docs/02-architecture.md](docs/02-architecture.md) | 4 脚本架构 + 数据流 |
| [docs/03-cli-reference.md](docs/03-cli-reference.md) | CLI 参数完整参考 |
| [docs/04-discrepancies.md](docs/04-discrepancies.md) | 实测数据 vs 方法论差异 |
| [docs/05-apc-strategy.md](docs/05-apc-strategy.md) | APC 三路径详细策略 |
| [docs/06-jif-verify.md](docs/06-jif-verify.md) | JIF 三源验证方法 |

---

## ⚙️ 依赖与限制

### 必需依赖

| 依赖 | 用途 | 安装 |
|---|---|---|
| Python 3.10+ | 工具本体 | 系统包管理器 |
| `requests` | HTTP 客户端 | `apt install python3-requests` / `pip install requests` |
| `beautifulsoup4` | HTML 解析 | `apt install python3-bs4` / `pip install beautifulsoup4` |

### 可选依赖

| 依赖 | 用途 |
|---|---|
| `playwright` | APC 优先级 3 (LetPub detail 页 JS 渲染) |
| `mihomo` / `clash` 等代理 | 绕过 GFW（国内访问 LetPub） |

### 限制

| 局限 | 影响 | 缓解 |
|---|---|---|
| LetPub 反爬升级 | 可能触发验证码 | 用代理 + 限速；`--workers 5` 足够安全 |
| JCR (journalmetrics.org) 403 | 三源验证拿不到 JCR | 跳过；用 LetPub + JIF 两源 |
| JIF(ManuSights) 无 API | 三源验证拿不到 JIF | 需 Selenium 手动；或跳过 |
| APC 官方页变化 | 优先级 1 失败 | 三级回退兜底 |
| LetPub 表格结构变化 | 所有脚本失效 | 维护 `OFFICIAL_APC_PAGES` + 解析逻辑 |

---

## 🤔 为什么这个项目

### 问题
LetPub 是中国研究者查期刊信息最权威的来源（CAS 分区、IF、录用率、审稿周期），但：
- 网页有反爬，需要 JavaScript 渲染才能看 detail 页
- 14 个爬虫工具都能做，但**选错工具浪费 84-93% 性能**
- 批量查询 5+ 期刊时，串行太慢

### 解决
**选对工具 + 选对并发策略**：
- 工具：**requests + BeautifulSoup**（LetPub 搜索页 SSR，0.99s）
- 并发：ThreadPool 5 worker，**0.64s/5 本**（4.1× 加速）
- APC：三级回退（官方 → DOAJ → Playwright）

### 性能 vs 复杂度

| 方案 | 速度 | 代码行数 | 依赖 | 推荐 |
|---|---|---|---|---|
| requests + BS4（采用）| ⭐⭐⭐⭐⭐ | ~30 行 | requests + bs4 | ✅ 场景 A/B |
| Cheerio (Node) | ⭐⭐⭐⭐⭐ | ~20 行 | cheerio | ✅ Node 场景 |
| Scrapy | ⭐⭐⭐ | ~200 行 | scrapy | ❌ 过度工程 |
| Playwright | ⭐⭐ | ~50 行 | playwright | ⚠️ 仅 detail 页 |
| Selenium | ⭐ | ~80 行 | selenium | ❌ 慢 |
| Crawl4AI | ⭐⭐ | ~100 行 | crawl4ai | ❌ 慢 + 模型依赖 |
| LLM (Firecrawl) | ⭐ | 0 行（API）| API key | ❌ SaaS 依赖 |

---

## 📦 安装（pip 模式）

```bash
# 从源码安装
git clone <repo-url> crawler_letpub
cd crawler_letpub
pip install -e .

# 从 PyPI（待发布）
pip install crawler-letpub

# 使用
letpub-search 0008-5472 --no-proxy
batch-search 0008-5472 1522-8517 --no-proxy
apc-fetcher 1474-760X --no-proxy
```

---

## 📝 版本

- **v1.0** (2026-06-09) — 从方法论沉淀为可执行工具集
  - 4 个核心脚本
  - 1 个 demo 脚本
  - 5 个测试文件
  - 6 个文档

## 📄 License

MIT

---

## 🙏 Acknowledgments

- LetPub (letpub.com.cn) — 数据源
- DOAJ (doaj.org) — OA 期刊 APC 数据
- 14 工具实测对比详见 `docs/01-methodology_v1.0.bak.md`
