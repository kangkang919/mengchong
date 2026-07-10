@echo off
chcp 65001 >nul
:: 萌宠档案 — 一键启动脚本
:: 功能：启动后端 + 自动打开浏览器 + 提示强制刷新

echo ============================================
echo  萌宠档案 — 一键启动
echo ============================================
echo.

:: 检查 Python
echo [1/4] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python，请安装 Python 3.10+ 并添加到 PATH
    pause
    exit /b 1
)
echo ✅ Python 已安装

:: 检查依赖
echo [2/4] 检查依赖...
python -c "import flask, PIL" >nul 2>&1
if errorlevel 1 (
    echo 📦 正在安装依赖...
    pip install -r server\requirements.txt
    if errorlevel 1 (
        echo ❌ 依赖安装失败
        pause
        exit /b 1
    )
) else (
    echo ✅ 依赖已安装
)

:: 启动后端（后台）
echo [3/4] 启动后端服务...
start /b python -m server.app > server_run.log 2>&1

:: 等待后端启动
echo ⏳ 等待服务启动...
timeout /t 3 /nobreak >nul

:: 验证后端是否启动
python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/', timeout=2)" >nul 2>&1
if errorlevel 1 (
    echo ⚠️ 服务启动中，再等 3 秒...
    timeout /t 3 /nobreak >nul
)

:: 打开浏览器
echo [4/4] 打开浏览器...
start http://localhost:5000

echo.
echo ============================================
echo  ✅ 萌宠档案已启动！
echo  🌐 访问地址：http://localhost:5000
echo.
echo  ⚠️  如果页面显示异常：
echo     请按 Ctrl+F5 强制刷新（清除缓存）
echo     或按 Ctrl+Shift+R 硬刷新
echo.
echo  💡  已移除外部字体 CDN 依赖，改用系统字体
echo      （不再因 CDN 故障导致页面空白）
echo      所有静态资源已加版本号参数（?v=2）
echo.
echo  🛑 关闭窗口即可停止服务
echo ============================================
echo.

:: 保持窗口打开，显示日志
echo 按任意键查看服务日志，或关闭窗口停止服务...
pause >nul

type server_run.log
echo.
pause
