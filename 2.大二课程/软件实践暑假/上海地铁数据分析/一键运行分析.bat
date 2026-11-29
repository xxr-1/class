@echo off
setlocal
cd /d "%~dp0"
echo ========================================
echo   Shanghai Metro Data Analysis
echo ========================================
if not exist ".venv\Scripts\python.exe" goto :setup
echo [1/3] Python environment found.
echo [2/3] Dependency installation skipped.
goto :run
:setup
echo [1/3] Creating the Python environment...
where py >nul 2>nul
if errorlevel 1 goto :use_python
py -3 -m venv .venv
goto :check_venv
:use_python
python -m venv .venv
:check_venv
if errorlevel 1 goto :error
echo [2/3] Installing dependencies. Keep the network connected...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error
:run
echo [3/3] Running analysis...
".venv\Scripts\python.exe" run_analysis.py
if errorlevel 1 goto :error
echo.
echo Analysis completed. Results are in the outputs folder.
start "" "outputs"
if exist "outputs\05_station_flow_map.html" start "" "outputs\05_station_flow_map.html"
echo.
pause
exit /b 0
:error
echo.
echo Execution failed. Review the error messages above.
echo Make sure Python 3 is installed and the network is available on first run.
pause
exit /b 1

