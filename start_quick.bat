@echo off
chcp 65001 >nul
title 企业管理系统

cd /d "%~dp0"

echo 启动后端...
start "Django :8000" cmd /c "cd /d %~dp0backend && venv\Scripts\activate.bat && python manage.py runserver 0.0.0.0:8000"

echo 启动前端...
start "Vite :5173" cmd /c "cd /d %~dp0frontend && npx vite --port 5173"

timeout /t 3 /nobreak >nul
start http://localhost:5173
echo 完成！ admin / admin123
