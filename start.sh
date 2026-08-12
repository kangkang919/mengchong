#!/bin/bash
# 萌宠档案 — 一键启动脚本（macOS / Linux 版，与 start.bat 等价）
# 功能：检查 Python → 检查/安装依赖 → 启动后端 → 探活 → 打开浏览器
# 停止服务：在本窗口按 Ctrl+C
set -u

echo "============================================"
echo " 萌宠档案 — 一键启动"
echo "============================================"
echo ""

cd "$(dirname "$0")" || exit 1

# 优先使用项目虚拟环境，其次系统 python3
if [ -x "./venv/bin/python" ]; then
    PYTHON="./venv/bin/python"
else
    PYTHON="python3"
fi

# [1/4] 检查 Python
echo "[1/4] 检查 Python 环境..."
if ! "$PYTHON" --version >/dev/null 2>&1; then
    echo "❌ 未找到 Python，请安装 Python 3.10+（或先创建虚拟环境：python3 -m venv venv）"
    exit 1
fi
echo "✅ Python 已就绪：$($PYTHON --version 2>&1)"

# [2/4] 检查依赖
echo "[2/4] 检查依赖..."
if ! "$PYTHON" -c "import flask, PIL" >/dev/null 2>&1; then
    echo "📦 正在安装依赖..."
    if ! "$PYTHON" -m pip install -r server/requirements.txt; then
        echo "❌ 依赖安装失败"
        exit 1
    fi
else
    echo "✅ 依赖已安装"
fi

# [3/4] 启动后端（后台）
echo "[3/4] 启动后端服务..."
"$PYTHON" -m server.app > server_run.log 2>&1 &
SERVER_PID=$!

stop_server() {
    echo ""
    echo "🛑 正在停止服务..."
    kill "$SERVER_PID" 2>/dev/null
    wait "$SERVER_PID" 2>/dev/null
    echo "✅ 服务已停止"
}
trap stop_server INT TERM

# 等待后端启动并探活
echo "⏳ 等待服务启动..."
sleep 3
if ! "$PYTHON" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/', timeout=2)" >/dev/null 2>&1; then
    echo "⚠️ 服务启动中，再等 3 秒..."
    sleep 3
    if ! "$PYTHON" -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/', timeout=2)" >/dev/null 2>&1; then
        echo "❌ 服务启动失败，日志如下："
        cat server_run.log
        kill "$SERVER_PID" 2>/dev/null
        exit 1
    fi
fi

# [4/4] 打开浏览器
echo "[4/4] 打开浏览器..."
open "http://localhost:5000" 2>/dev/null || echo "（无法自动打开浏览器，请手动访问 http://localhost:5000）"

echo ""
echo "============================================"
echo " ✅ 萌宠档案已启动！"
echo " 🌐 访问地址：http://localhost:5000"
echo ""
echo " ⚠️  如果页面显示异常：请按 Cmd+Shift+R 强制刷新（清除缓存）"
echo " 🛑 按 Ctrl+C 停止服务"
echo "============================================"
echo ""
echo "—— 服务日志（实时）——"
tail -f server_run.log
