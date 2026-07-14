@echo off
REM stop.bat - Stop ONLY the services started by start.bat (uses .pids file)
REM IMPORTANT: Only kills PIDs recorded in .pids - never uses taskkill /IM
REM which could accidentally kill other processes.

echo Stopping Cleveland-Cliffs Order Hold Enrichment services...
if exist .pids (
    for /f %%p in (.pids) do (
        if not "%%p"=="" (
            tasklist /FI "PID eq %%p" 2>nul | find "%%p" >nul
            if not errorlevel 1 (
                echo   Stopping PID %%p...
                taskkill /PID %%p /F >nul 2>&1
                echo   OK PID %%p stopped
            ) else (
                echo   OK PID %%p already stopped
            )
        )
    )
    del .pids
    echo.
    echo All services stopped successfully
) else (
    echo No .pids file found - services may not be running or were stopped already
    echo If services are still running, you may need to stop them manually
)
