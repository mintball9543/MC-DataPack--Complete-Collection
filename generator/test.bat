@echo off
cd /d "%~dp0"
python test_server.py %*
pause
