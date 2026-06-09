#!/bin/bash
# run_full_demo.sh - 4 场景端到端演示
set -e
PROJ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJ"

echo "============================================"
echo "  Crawler LetPub v1.0 完整功能演示"
echo "============================================"
echo

echo "[1/4] 场景 A：单刊查询（0.99s/本）"
/usr/bin/python3 src/letpub_search.py 0008-5472 --no-proxy

echo
echo "[2/4] 场景 B：批量并发（5 刊 0.64s 4.1x 加速）"
/usr/bin/python3 src/batch_search.py \
  0008-5472 1522-8517 1474-760X 1672-0229 2211-1247 \
  --no-proxy

echo
echo "[3/4] 场景 C：APC 三级回退"
/usr/bin/python3 src/apc_fetcher.py 1474-760X --no-proxy
/usr/bin/python3 src/apc_fetcher.py 0008-5472 --no-proxy

echo
echo "[4/4] 场景 D：IF 三源验证"
/usr/bin/python3 src/jif_verify.py 0008-5472 "Cancer Research" --no-proxy

echo
echo "============================================"
echo "  ✅ 4 场景演示完成"
echo "============================================"
