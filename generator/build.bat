@echo off
cd /d "%~dp0"
rem 사용법: build.bat              (tools\server\server.jar 사용)
rem         build.bat --version 26.4  (해당 버전 server.jar 자동 다운로드 후 생성)
python build.py %*
pause
