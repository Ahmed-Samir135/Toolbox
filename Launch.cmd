@echo off
set "PY=%~dp0..\..\WinPython64-3.13.18.0dot\WPy64-313180\python\python.exe"
if not exist "%PY%" set "PY=%USERPROFILE%\STC_files\WinPython64-3.13.18.0dot\WPy64-313180\python\python.exe"
"%PY%" -B "%~dp0toolbox.py"
if errorlevel 1 pause
