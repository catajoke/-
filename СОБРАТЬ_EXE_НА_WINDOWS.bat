@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Устанавливаем нужные библиотеки...
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Не удалось установить библиотеки. Установи Python 3 с python.org и повтори.
  pause
  exit /b 1
)
echo Собираем CatDesktop.exe...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name CatDesktop --add-data "assets;assets" cat_desktop.py
if errorlevel 1 (
  echo Сборка не удалась.
  pause
  exit /b 1
)
echo.
echo Готово! Файл находится в папке dist: dist\CatDesktop.exe
pause
