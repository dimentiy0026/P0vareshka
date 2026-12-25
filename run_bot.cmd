@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Запуск бота Поварёшка (токен берётся из config.json)...
python bot\bot.py
pause
