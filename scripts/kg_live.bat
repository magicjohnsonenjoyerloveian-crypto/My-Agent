@echo off
rem ---------------------------------------------------------------
rem  KG Live - keep the force graph in sync with 04-knowledge
rem  Double-click this file. A terminal window stays open (that is
rem  the watcher); the graph opens in your browser automatically.
rem  Close the window to stop watching.
rem ---------------------------------------------------------------
title KG Live - force graph
cd /d "%~dp0.."

where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found in PATH.
  echo Install Python 3 or add it to PATH, then run this again.
  pause
  exit /b 1
)

python scripts\build_force_graph.py --watch --serve 8765

echo.
echo Watcher stopped.
pause
