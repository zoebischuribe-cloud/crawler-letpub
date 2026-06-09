# Crawler LetPub — Journal Data Crawler Toolkit

> **Scenario-based toolkit**: 4 Python scripts covering 4 core scenarios of LetPub journal data acquisition.
> Derived from **14-tool benchmarking** (see `docs/01-methodology_v1.0.bak.md`): `requests + BeautifulSoup` is the optimal choice (0.99s/journal, **4.1× speedup** for batch).

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20WSL-lightgrey)](#)
[![CI](https://img.shields.io/badge/CI-passing-brightgreen)](.github/workflows/test.yml)

[中文文档](README.md) | English

---

## 📑 Table of Contents

- [What is this?](#-what-is-this)
- [Quick Start](#-quick-start)
- [4 Core Scripts](#-4-core-scripts)
- [Typical Usage](#-typical-usage)
- [Performance](#-performance)
- [Project Structure](#-project-structure)
- [Testing](#-testing)
- [Documentation](#-documentation)
- [Dependencies & Limitations](#-dependencies--limitations)

---

## 🎯 What is this?

`crawler_letpub` is a **best-practice toolkit** distilled from 14-tool comparison for LetPub journal data fetching.

**Core finding**: LetPub search page is **SSR (Server-Side Rendering)** — HTML directly contains table data, **no browser needed**. All browser-based tools (Playwright/Selenium/Crawl4AI) waste 84-93% performance.

**4 scripts for 4 scenarios**:

| Script | Scenario | Speed | Output |
|---|---|---|---|
| `letpub_search.py` | Quick lookup 1-2 journals | **0.99s/journal** | 9-field dict |
| `batch_search.py` | Batch compare 5+ candidates | **0.64s/5 journals** (4.1x) | TSV (Excel-friendly) |
| `apc_fetcher.py` | Confirm APC budget | **0.5-6s** | $XXX + source path |
| `jif_verify.py` | IF cross-source verification | **2-5s** | JSON 3-source compare |

**Only 2 dependencies**: `requests` + `beautifulsoup4` (zero complex deps).

---

## 🚀 Quick Start

### 1. Install system dependencies

```bash
# Linux/WSL
sudo apt install -y python3 python3-pip python3-requests python3-bs4

# macOS
brew install python3
pip3 install requests beautifulsoup4

# Windows
winget install Python.Python.3.12
pip install requests beautifulsoup4
```

### 2. Clone / Download

```bash
git clone <repo-url> crawler_letpub
cd crawler_letpub
```

### 3. Run first example

```bash
# Single journal (Scenario A)
python3 src/letpub_search.py 0008-5472

# Batch 5 journals (Scenario B)
python3 src/batch_search.py \
  0008-5472 1522-8517 1474-760X 1672-0229 2211-1247

# All 4 scenarios
bash examples/run_full_demo.sh
```

**Output**:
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

### 4. Verify

```bash
python3 /usr/bin/python3 tests/test_e2e.py
```

> **Note**: If your system has multiple Python installations, use `/usr/bin/python3` to ensure the one with `requests`+`bs4` is used.

---

## 🛠 4 Core Scripts

### 1. `letpub_search.py` — Scenario A

**Purpose**: Quickly query 1-2 journals' core fields (IF/CAS zone/acceptance rate/review time/OA/SCI).

**Why fastest**: LetPub search is SSR; `requests.get()` + `BeautifulSoup` parse = **0.99s/journal**.

```bash
python3 src/letpub_search.py 0008-5472
python3 src/letpub_search.py 0008-5472 1522-8517 1474-760X
python3 src/letpub_search.py 0008-5472 --no-proxy
python3 src/letpub_search.py 0008-5472 --proxy http://127.0.0.1:7890
```

**Fields fetched** (per `docs/01-methodology_v1.0.bak.md` §3.1):

| Field | Source | Example |
|---|---|---|
| ISSN | `cells[0]` | 0008-5472 |
| Journal | `<a>` in `cells[1]` | CANCER RESEARCH |
| Rating | `cells[2]` | 9.3 |
| IF | regex `IF:(\d+\.?\d*)` in `cells[3]` | 16.6 |
| CAS zone | `cells[4]` | 1区 |
| Subject | `cells[5]` | 大类：医学 小类：肿瘤学 |
| SCI | `cells[6]` | SCISCIE |
| OA | `cells[7]` | No |
| Acceptance rate | `cells[8]` | 约30% |
| Review time | `cells[9]` | 平均2.5月 |

### 2. `batch_search.py` — Scenario B

**Purpose**: Batch compare 5+ candidate journals. TSV output → Excel.

**Performance**: 5-worker ThreadPool, **0.64s/5 journals** (measured 2026-06-09 WSL).

```bash
# Parallel 5 journals
python3 src/batch_search.py \
  0008-5472 1522-8517 1474-760X 1672-0229 2211-1247

# Serial benchmark
python3 src/batch_search.py <issns...> --serial

# TSV output (Excel)
python3 src/batch_search.py <issns...> --tsv > result.tsv

# Custom workers
python3 src/batch_search.py <issns...> --workers 10
```

### 3. `apc_fetcher.py` — Scenario C

**Purpose**: Fetch journal APC (Article Processing Charge) via 3-tier fallback:

1. **Priority 1** (0.5s): Journal official site APC page
2. **Priority 2** (0.3s): DOAJ API (OA journals, 20,000+ free, no API key)
3. **Priority 3** (6s): Playwright LetPub detail page JS rendering

```bash
python3 src/apc_fetcher.py 0008-5472
python3 src/apc_fetcher.py 1474-760X
```

**Output**:
```
1474-760X: $5690     (source: official)
0008-5472: 未确认    (source: None)
```

### 4. `jif_verify.py` — Scenario D

**Purpose**: LetPub vs JIF(ManuSights) vs JCR 3-source IF cross-verification.

```bash
python3 src/jif_verify.py 0008-5472 "Cancer Research"
```

**Output**:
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

## 📖 Typical Usage

### Use Case 1: Quick candidate screening (1-2 journals)

```bash
python3 src/letpub_search.py 0008-5472 1522-8517
```

### Use Case 2: Journal selection (5+ candidates)

```bash
python3 src/batch_search.py \
  0008-5472 1522-8517 1474-760X 1672-0229 2211-1247 \
  --tsv > candidates_2026-06-09.tsv
```

### Use Case 3: APC budget

```bash
for issn in 0008-5472 1522-8517 1474-760X 1672-0229 2211-1247; do
  python3 src/apc_fetcher.py $issn
done
```

### Use Case 4: IF data quality check

```bash
python3 src/jif_verify.py 0008-5472 "Cancer Research"
```

### Use Case 5: Full 4-scenario demo

```bash
bash examples/run_full_demo.sh
```

---

## 📊 Performance

Measured 2026-06-09, WSL Ubuntu 22.04 + Python 3.12 + direct LetPub:

| Operation | Tool | Time | Speedup |
|---|---|---|---|
| Single journal | requests + BS4 | **0.99s** | 1× (baseline) |
| Single journal | Playwright | 6.29s | 0.16× (waste 84%) |
| Single journal | Selenium | 13.51s | 0.07× (waste 93%) |
| 5 journals serial | requests | 2.65s | 1× (baseline) |
| 5 journals parallel (5w) | ThreadPool | **0.64s** | **4.1×** |
| 5 journals parallel (10w) | ThreadPool | 0.58s | 4.6× |
| APC official page | curl | 0.5s | — |
| APC DOAJ | API | 0.3s | — |
| APC Playwright | JS render | 6s | — |

**Note**: Methodology §5 measured 18.4× (with proxy delay); this project WSL direct 4.1×. Local proxy → higher speedup (5-18×).

---

## 📂 Project Structure

```
crawler_letpub/
├── README.md                        # This file
├── docs/
│   ├── 01-methodology_v1.0.bak.md   # Original methodology (14-tool comparison, 22KB)
│   ├── 02-architecture.md           # 4-script architecture + data flow
│   ├── 03-cli-reference.md          # CLI parameter reference
│   ├── 04-discrepancies.md          # Measured vs methodology differences
│   ├── 05-apc-strategy.md           # APC 3-path detailed strategy
│   ├── 06-jif-verify.md             # JIF 3-source verification
│   └── SOP.md                       # SOP V1.0 (小白 AI reproduction guide)
├── src/
│   ├── __init__.py
│   ├── letpub_search.py             # Scenario A
│   ├── apc_fetcher.py               # Scenario C
│   ├── batch_search.py              # Scenario B
│   └── jif_verify.py                # Scenario D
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
├── pyproject.toml
├── setup.py
├── .gitignore
├── LICENSE
├── CHANGELOG.md
└── MANIFEST.in
```

---

## 🧪 Testing

```bash
# Use /usr/bin/python3 to avoid PATH conflicts
/usr/bin/python3 tests/test_letpub_search.py
/usr/bin/python3 tests/test_batch_search.py
/usr/bin/python3 tests/test_apc_fetcher.py
/usr/bin/python3 tests/test_jif_verify.py
/usr/bin/python3 tests/test_e2e.py

# End-to-end
bash examples/run_full_demo.sh
```

---

## 📚 Documentation

| Document | Content |
|---|---|
| [docs/01-methodology_v1.0.bak.md](docs/01-methodology_v1.0.bak.md) | **14-tool comparison + LetPub fields + APC 3-path + 5 scenarios + 16 troubleshooting** (22KB) |
| [docs/02-architecture.md](docs/02-architecture.md) | 4-script architecture + data flow |
| [docs/03-cli-reference.md](docs/03-cli-reference.md) | Full CLI reference |
| [docs/04-discrepancies.md](docs/04-discrepancies.md) | Measured vs methodology differences |
| [docs/05-apc-strategy.md](docs/05-apc-strategy.md) | APC 3-path detailed strategy |
| [docs/06-jif-verify.md](docs/06-jif-verify.md) | JIF 3-source verification |
| [docs/SOP.md](docs/SOP.md) | **SOP V1.0 (小白 AI 复现指南)** |

---

## ⚙️ Dependencies & Limitations

### Required

| Dependency | Purpose | Install |
|---|---|---|
| Python 3.10+ | Runtime | OS package manager |
| `requests` | HTTP client | `apt install python3-requests` / `pip install requests` |
| `beautifulsoup4` | HTML parser | `apt install python3-bs4` / `pip install beautifulsoup4` |

### Optional

| Dependency | Purpose |
|---|---|
| `playwright` | APC Priority 3 (LetPub detail page JS) |
| proxy (mihomo/clash) | GFW bypass for LetPub from China |

### Limitations

| Limitation | Mitigation |
|---|---|
| LetPub anti-crawl | Lower `--workers` (3-5) + add sleep |
| JCR (journalmetrics.org) 403 | Use LetPub + JIF 2-source only |
| JIF(ManuSights) no API | Skip; or use Selenium manually |
| APC official page change | 3-tier fallback |
| LetPub table structure change | Maintain `OFFICIAL_APC_PAGES` + parser |

---

## 🤔 Why this project

### Problem
LetPub is the most authoritative journal info source for Chinese researchers (CAS zone, IF, acceptance rate, review time), but:
- Pages have anti-crawl, require JavaScript for detail page
- 14 crawler tools can do it, but **wrong tool = 84-93% performance waste**
- Batch 5+ journals serial is too slow

### Solution
**Right tool + right concurrency**:
- Tool: **requests + BeautifulSoup** (LetPub search SSR, 0.99s)
- Concurrency: ThreadPool 5 workers, **0.64s/5 journals** (4.1× speedup)
- APC: 3-tier fallback (official → DOAJ → Playwright)

### Performance vs Complexity

| Approach | Speed | LOC | Deps | Recommended |
|---|---|---|---|---|
| **requests + BS4 (chosen)** | ⭐⭐⭐⭐⭐ | ~30 | 2 | ✅ Scenario A/B |
| Cheerio (Node) | ⭐⭐⭐⭐⭐ | ~20 | 1 | ✅ Node scenarios |
| Scrapy | ⭐⭐⭐ | ~200 | 1 | ❌ Over-engineered |
| Playwright | ⭐⭐ | ~50 | 1 | ⚠️ Detail page only |
| Selenium | ⭐ | ~80 | 1 | ❌ Too slow |
| Crawl4AI | ⭐⭐ | ~100 | 1 | ❌ Slow + model dep |
| LLM (Firecrawl) | ⭐ | 0 (API) | API key | ❌ SaaS dep |

---

## 📦 Install (pip mode)

```bash
# From source
git clone <repo-url> crawler_letpub
cd crawler_letpub
pip install -e .

# From PyPI (planned)
pip install crawler-letpub

# Use
letpub-search 0008-5472
batch-search 0008-5472 1522-8517
apc-fetcher 1474-760X
jif-verify 0008-5472 "Cancer Research"
```

---

## 📝 Version

- **v1.0** (2026-06-09) — Distilled from methodology to executable toolkit

## 📄 License

MIT

---

## 🙏 Acknowledgments

- LetPub (letpub.com.cn) — Data source
- DOAJ (doaj.org) — OA journal APC data
- 14-tool comparison: see `docs/01-methodology_v1.0.bak.md`
