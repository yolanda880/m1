@echo off
chcp 65001 >nul
echo.
echo ========================================
echo     Todo 应用 - 一键启动
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] 正在启动后端服务器...
cd backend
if not exist venv (
    echo 首次运行，正在创建虚拟环境...
    python -m venv venv
    call venv\Scripts\activate
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate
)
start "Todo 后端" cmd /k "title Todo Backend (Port 8000) && uvicorn app.main:app --reload --port 8000"
cd ..

echo [2/2] 正在启动前端服务器...
timeout /t 2 /nobreak >nul
cd frontend
if not exist node_modules (
    echo 首次运行，正在安装依赖...
    call npm install
)
start "Todo 前端" cmd /k "title Todo Frontend (Port 5173) && npm run dev"
cd ..

echo.
echo ========================================
echo ✅ 应用启动成功！
echo ========================================
echo.
echo 📱 前端地址: http://localhost:5173
echo 🔧 后端地址: http://localhost:8000
echo 📚 API文档:  http://localhost:8000/docs
echo.
echo 💡 提示: 请等待几秒钟让服务器完全启动
echo 💡 关闭弹出的两个窗口即可停止服务器
echo.
echo 按任意键打开浏览器...
pause >nul

start http://localhost:5173

echo.
echo 按任意键关闭此窗口...
pause >nul
