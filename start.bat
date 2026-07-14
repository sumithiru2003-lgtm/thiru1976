@echo off
REM start.bat - Start the Cleveland-Cliffs Order Hold Enrichment Application (Windows)
setlocal enabledelayedexpansion

echo === Checking prerequisites ===

REM Check Python 3.10+
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install from https://python.org
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do set PYTHON_VER=%%v
echo OK Python %PYTHON_VER%

REM Check Node.js 18+
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js not found. Install from https://nodejs.org
    exit /b 1
)
for /f "tokens=1" %%v in ('node --version') do set NODE_VER=%%v
echo OK Node.js %NODE_VER%

REM Check npm
npm --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: npm not found
    exit /b 1
)
for /f "tokens=1" %%v in ('npm --version') do set NPM_VER=%%v
echo OK npm %NPM_VER%
echo.

REM === Find available ports ===
echo === Detecting available ports ===
set BACKEND_PORT=9000
:find_backend_port
netstat -an | find ":%BACKEND_PORT% " >nul 2>&1
if not errorlevel 1 (
    echo Port %BACKEND_PORT% in use, trying next...
    set /a BACKEND_PORT+=1
    goto find_backend_port
)
echo   Backend port:  %BACKEND_PORT%

set FRONTEND_PORT=5173
:find_frontend_port
netstat -an | find ":%FRONTEND_PORT% " >nul 2>&1
if not errorlevel 1 (
    echo Port %FRONTEND_PORT% in use, trying next...
    set /a FRONTEND_PORT+=1
    goto find_frontend_port
)
echo   Frontend port: %FRONTEND_PORT%
echo.

REM === Update configuration files ===
echo === Updating configuration files ===

REM Update shared_config.json using PowerShell
if exist "shared_config.json" (
    powershell -Command "$cfg = Get-Content 'shared_config.json' | ConvertFrom-Json; if (-not $cfg.api) { $cfg | Add-Member -MemberType NoteProperty -Name api -Value @{} }; $cfg.api.backend_port = %BACKEND_PORT%; $cfg.api.frontend_port = %FRONTEND_PORT%; $cfg | ConvertTo-Json -Depth 10 | Set-Content 'shared_config.json'" && (
        echo   Updated shared_config.json
    ) || (
        echo   WARNING: Failed to update shared_config.json, frontend may use default ports
    )
)

REM Update frontend .env
if exist "frontend" (
    if not exist "frontend\.env" (
        echo VITE_API_URL=http://localhost:%BACKEND_PORT% > frontend\.env
        echo   Created frontend\.env
    ) else (
        powershell -Command "(Get-Content frontend\.env) -replace 'VITE_API_URL=.*', 'VITE_API_URL=http://localhost:%BACKEND_PORT%' | Set-Content frontend\.env" 2>nul
        echo   Updated frontend\.env
    )
)

REM Set environment variables
if not defined DATABASE_URL set DATABASE_URL=sqlite:///./workspace/app.db
if not defined JWT_SECRET set JWT_SECRET=dev-secret-please-change-in-production-minimum-32-chars
set CORS_ORIGINS=http://localhost:%FRONTEND_PORT%
if not defined LOG_LEVEL set LOG_LEVEL=INFO
if not defined RETENTION_DAYS set RETENTION_DAYS=90
echo.

REM === Backend setup ===
echo === Setting up backend ===

REM Create workspace directories
if not exist "workspace\inbound" mkdir workspace\inbound
if not exist "workspace\staging" mkdir workspace\staging
if not exist "workspace\outbound" mkdir workspace\outbound
echo   Workspace directories created

REM Create virtual environment
if not exist ".venv" (
    echo   Creating Python virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
call .venv\Scripts\activate.bat
echo   Virtual environment activated

REM Install backend dependencies
echo   Installing backend dependencies...
if exist "pyproject.toml" (
    pip install . -q
) else (
    echo   ERROR: pyproject.toml not found
    exit /b 1
)
echo   Backend dependencies installed

REM Initialize database and seed users
echo   Initializing database and seeding users...
python -m app.seed 2>nul
echo.

REM Start backend
echo === Starting backend ===
echo   Backend API starting on http://localhost:%BACKEND_PORT%
start /b uvicorn app.main:app --host 0.0.0.0 --port %BACKEND_PORT% >nul 2>&1
timeout /t 2 >nul

REM Get backend PID and save
for /f "skip=3 tokens=2" %%a in ('tasklist /fi "imagename eq python.exe" /fo list ^| findstr "PID"') do (
    set BACKEND_PID=%%a
    echo !BACKEND_PID! > .pids
    goto backend_started
)
:backend_started
echo   Backend PID: !BACKEND_PID!
echo.

REM === Frontend setup ===
if exist "frontend\package.json" (
    echo === Setting up frontend ===
    cd frontend
    
    REM Install frontend dependencies
    echo   Installing frontend dependencies...
    call npm install -q
    echo   Frontend dependencies installed
    echo.
    
    REM Start frontend
    echo === Starting frontend ===
    echo   Frontend starting on http://localhost:%FRONTEND_PORT%
    start /b npm run dev -- --port %FRONTEND_PORT% --host >nul 2>&1
    timeout /t 2 >nul
    
    cd ..
    
    REM Append frontend PID
    for /f "skip=3 tokens=2" %%a in ('tasklist /fi "imagename eq node.exe" /fo list ^| findstr "PID"') do (
        set FE_PID=%%a
        echo !FE_PID! >> .pids
        goto frontend_started
    )
    :frontend_started
    echo   Frontend PID: !FE_PID!
)

echo.
echo ================================================================
echo   Cleveland-Cliffs Order Hold Enrichment MVP
echo ================================================================
echo.
echo === Services Running ===
echo   Backend API:  http://localhost:%BACKEND_PORT%
echo   API Docs:     http://localhost:%BACKEND_PORT%/api/v1
if exist "frontend\package.json" (
    echo   Frontend UI:  http://localhost:%FRONTEND_PORT%
    echo   Login Page:   http://localhost:%FRONTEND_PORT%/login
    echo   Dashboard:    http://localhost:%FRONTEND_PORT%/dashboard
)
echo.
echo === Default Credentials ===
echo   Admin:         admin@example.com / admin123
echo   Operator:      operator@example.com / operator123
echo   Data Steward:  steward@example.com / steward123
echo   Audit Rev.:    auditor@example.com / auditor123
echo   Support:       support@example.com / support123
echo.
echo === Database ===
echo   Location: %DATABASE_URL%
echo.
echo Press Ctrl+C to stop, or run stop.bat
echo ================================================================
echo.
pause
