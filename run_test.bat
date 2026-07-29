@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Step 1: Check Python === > mc_server.log 2>&1
where python >> mc_server.log 2>&1
python --version >> mc_server.log 2>&1
echo === Step 2: Run Server === >> mc_server.log 2>&1
python -m server.app >> mc_server.log 2>&1
echo === Done === >> mc_server.log 2>&1
