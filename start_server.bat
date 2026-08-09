@echo off
chcp 65001
cd /d "%~dp0"
call bioheals\Scripts\activate.bat
python app.py
pause
