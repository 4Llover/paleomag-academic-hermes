#!/bin/bash
# Academic Translator — 一键翻译脚本
# 用法: ./translate.sh <markdown文件或zotero key> [输出目录] [--zotero]

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TRANSLATE_PY="${SCRIPT_DIR}/translate.py"

# 检查依赖
python3 -c "import openai" 2>/dev/null || {
    echo "❌ 缺少 openai 库，正在安装..."
    pip install openai -q
}

# 运行翻译
python3 "$TRANSLATE_PY" "$@"
