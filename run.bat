@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

:: --- Configuration ---
set PORT=8000
set TITLE=Support Intel AI Launcher
title %TITLE%

:: --- UI Header ---
cls
echo ============================================================
echo           SUPPORT INTEL AI - INTELLIGENT LAUNCHER
echo ============================================================
echo.

:: --- 1. Python Detection ---
echo [STEP 1/4] Detecting Environment...
if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
    echo [OK] Found Virtual Environment ^(.venv^)
) else (
    where python >nul 2>&1
    if not errorlevel 1 (
        set "PY=python"
        echo [WARN] .venv not found, using global Python
    ) else (
        where py >nul 2>&1
        if not errorlevel 1 (
            set "PY=py"
            echo [WARN] .venv not found, using 'py' launcher
        ) else (
            echo [ERROR] Python not found. Please install Python and add it to PATH.
            pause
            exit /b 1
        )
    )
)

:: --- 2. Port Check & Resolution ---
echo [STEP 2/4] Checking Port %PORT%...
set "PORT_PID="
for /f "tokens=*" %%P in ('powershell -NoProfile -Command "$c=Get-NetTCPConnection -LocalPort %PORT% -State Listen -ErrorAction SilentlyContinue; if($c){$c[0].OwningProcess}"') do set "PORT_PID=%%P"

if defined PORT_PID (
    echo [CONFLICT] Port %PORT% is already in use by PID %PORT_PID%.
    set /p "choice=Would you like to terminate the existing process? (y/n): "
    if /I "!choice!"=="y" (
        taskkill /F /PID %PORT_PID% >nul 2>&1
        echo [OK] Terminated PID %PORT_PID%.
        timeout /t 1 >nul
    ) else (
        echo [INFO] Continuing without terminating. Startup may fail if port is locked.
    )
) else (
    echo [OK] Port %PORT% is available.
)

:: --- 3. Directory & Dependency Check ---
echo [STEP 3/4] Validating Workspace...
if not exist "models" mkdir "models"
if not exist "data" mkdir "data"
if not exist "output" mkdir "output"

:: Quick dependency check (import core libs)
%PY% -c "import uvicorn, fastapi, sklearn, joblib" >nul 2>&1
if errorlevel 1 (
    echo [INFO] Missing dependencies or first-time setup. Installing requirements...
    %PY% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [ERROR] Failed to install requirements. Please check your internet connection.
        pause
        exit /b 1
    )
)
echo [OK] Workspace and dependencies validated.

:: --- Optional: Training ---
if /I "%~1"=="train" (
    echo [TRAINING] Running model training...
    %PY% -m src.train_model
    if errorlevel 1 (
        echo [ERROR] Training failed.
        pause
        exit /b 1
    )
    echo [OK] Training completed successfully.
)

:: --- 4. Launching ---
echo [STEP 4/4] Starting API Server ^& Dashboard...
echo [INFO] Access the dashboard at: http://localhost:%PORT%
echo [INFO] Press Ctrl+C to stop the server.
echo.

:: Start the browser with a small delay to allow server initialization
start /b cmd /c "timeout /t 2 >nul && start http://localhost:%PORT%"

:: Start the server
%PY% server.py

if errorlevel 1 (
    echo.
    echo [CRITICAL] Server crashed or failed to start.
    echo [TIP] Check if another application is using port %PORT%.
    pause
)

endlocal