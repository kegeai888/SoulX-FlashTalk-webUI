#!/bin/bash

# SoulX-FlashTalk WebUI 启动脚本
# 作者: 科哥
# 功能: 检查端口占用、激活环境、启动 WebUI

set -e  # 遇到错误立即退出

# 配置
PORT=7860
ENV_NAME="py312"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "========================================="
echo "  SoulX-FlashTalk WebUI 启动脚本"
echo "========================================="
echo ""

# 1. 检查端口占用
echo "[1/4] 检查端口 $PORT 占用情况..."
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️  端口 $PORT 被占用，正在终止占用进程..."

    # 获取占用端口的进程 PID
    PID=$(lsof -Pi :$PORT -sTCP:LISTEN -t)

    if [ -n "$PID" ]; then
        echo "   发现进程 PID: $PID"

        # 优雅终止进程
        kill -TERM $PID 2>/dev/null || true

        # 等待进程终止
        for i in {1..5}; do
            if ! kill -0 $PID 2>/dev/null; then
                echo "✅ 进程已优雅终止"
                break
            fi
            sleep 1
        done

        # 如果还未终止，强制 kill
        if kill -0 $PID 2>/dev/null; then
            echo "   进程未响应，强制终止..."
            kill -9 $PID 2>/dev/null || true
            sleep 1
        fi
    fi

    # 再次检查端口
    if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        echo "❌ 端口 $PORT 仍被占用，启动失败"
        exit 1
    fi

    echo "✅ 端口 $PORT 已释放"
    sleep 2  # 等待 2 秒确保端口完全释放
else
    echo "✅ 端口 $PORT 可用"
fi

echo ""

# 2. 激活 conda 环境
echo "[2/4] 激活 conda 环境: $ENV_NAME..."

# 初始化 conda
if [ -f "/usr/local/miniconda3/etc/profile.d/conda.sh" ]; then
    source "/usr/local/miniconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/miniconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/miniconda3/etc/profile.d/conda.sh"
elif [ -f "$HOME/anaconda3/etc/profile.d/conda.sh" ]; then
    source "$HOME/anaconda3/etc/profile.d/conda.sh"
elif [ -f "/opt/conda/etc/profile.d/conda.sh" ]; then
    source "/opt/conda/etc/profile.d/conda.sh"
else
    echo "❌ 未找到 conda，请先安装 Anaconda 或 Miniconda"
    exit 1
fi

# 激活环境
if conda env list | grep -q "^$ENV_NAME "; then
    conda activate $ENV_NAME
    echo "✅ 环境 $ENV_NAME 已激活"
else
    echo "❌ 环境 $ENV_NAME 不存在，请先创建环境"
    echo "   创建命令: conda create -n $ENV_NAME python=3.12"
    exit 1
fi

echo ""

# 3. 检查依赖
echo "[3/4] 检查依赖..."

# 检查 Python 版本
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "   Python 版本: $PYTHON_VERSION"

# 检查关键包
if ! python -c "import gradio" 2>/dev/null; then
    echo "❌ Gradio 未安装，请运行: pip install gradio>=5.49.1"
    exit 1
fi

if ! python -c "import torch" 2>/dev/null; then
    echo "❌ PyTorch 未安装，请参考 README.md 安装依赖"
    exit 1
fi

echo "✅ 依赖检查通过"
echo ""

# 4. 启动 WebUI
echo "[4/4] 启动 WebUI..."
echo "   访问地址: http://localhost:$PORT"
echo "   按 Ctrl+C 停止服务"
echo ""
echo "========================================="
echo ""

cd "$SCRIPT_DIR"
python webui/app.py --port $PORT --host 0.0.0.0

# 脚本结束
echo ""
echo "========================================="
echo "  WebUI 已停止"
echo "========================================="
