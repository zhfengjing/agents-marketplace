#!/bin/bash
# Gemini 手动代码审查脚本
# 用于手动触发代码审查，不需要 git commit

set -e

echo "🤖 Gemini 手动代码审查工具"
echo "=============================="
echo ""

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

# 检查是否提供了文件参数
if [ $# -eq 0 ]; then
    echo "📋 审查所有暂存的文件..."
    python3 "$SCRIPT_DIR/gemini_reviewer.py"
else
    echo "📋 审查指定的文件..."

    # 临时暂存指定的文件
    for file in "$@"; do
        if [ -f "$file" ]; then
            echo "  - $file"
            git add "$file" 2>/dev/null || true
        else
            echo "  ⚠️  文件不存在: $file"
        fi
    done

    python3 "$SCRIPT_DIR/gemini_reviewer.py"

    # 可选：取消暂存
    # git reset HEAD "$@" 2>/dev/null || true
fi

echo ""
echo "✅ 审查完成！"
