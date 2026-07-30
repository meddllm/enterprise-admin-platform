@echo off
chcp 65001 >nul
title 企业管理系统 - 启动中...

echo ============================================
echo   企业管理系统 - 启动脚本
echo ============================================
echo.

cd /d "%~dp0"

:: ── 检查 Python ──
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3
    pause
    exit /b 1
)

:: ── 检查 Node.js ──
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未找到 Node.js，请先安装 Node.js
    pause
    exit /b 1
)

:: ── 安装后端依赖 ──
echo [1/5] 检查后端依赖...
cd backend
if not exist "venv\" (
    echo   创建虚拟环境...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)
echo   后端依赖就绪

:: ── 数据库迁移 ──
echo.
echo [2/5] 执行数据库迁移...
python manage.py migrate --run-syncdb
echo   迁移完成

:: ── 种子数据 ──
echo.
echo [3/5] 初始化种子数据...
python seed_data.py
echo   种子数据就绪

:: ── 安装前端依赖 ──
echo.
echo [4/5] 检查前端依赖...
cd ..\frontend
if not exist "node_modules\" (
    echo   安装前端依赖（可能需要几分钟）...
    npm install
)
echo   前端依赖就绪

:: ── 启动服务 ──
echo.
echo [5/5] 启动服务...

:: 启动 Django 后端（新窗口）
start "Django Backend :8000" cmd /c "cd /d %~dp0backend && venv\Scripts\activate.bat && python manage.py runserver 0.0.0.0:8000"

:: 等待后端启动
echo   等待后端启动...
timeout /t 3 /nobreak >nul

:: 启动 Vite 前端（新窗口）
start "Vite Frontend :5173" cmd /c "cd /d %~dp0frontend && npx vite --port 5173"

:: 等待前端启动
timeout /t 3 /nobreak >nul

:: ── 打开浏览器 ──
echo.
echo ============================================
echo   启动完成！正在打开浏览器...
echo   后端:  http://localhost:8000
echo   前端:  http://localhost:5173
echo   账号: admin / admin123
echo         user1 / user1234
echo ============================================
start http://localhost:5173

pause
