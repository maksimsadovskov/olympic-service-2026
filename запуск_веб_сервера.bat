@echo off
chcp 65001 >nul
echo ========================================
echo  Запуск веб-сервера Олимпийского сервиса
echo ========================================
echo.

echo Проверка установки Flask...
python -c "import flask" 2>nul
if errorlevel 1 (
    echo Flask не установлен. Устанавливаю...
    python -m pip install flask
    if errorlevel 1 (
        echo Ошибка установки Flask!
        pause
        exit /b 1
    )
    echo Flask установлен успешно!
    echo.
)

echo Запуск веб-сервера...
echo.

REM Переходим в папку, где находится батник
cd /d "%~dp0"

echo ========================================
echo  Сервер запущен!
echo  Открой в браузере: http://127.0.0.1:5000
echo  Для остановки нажми Ctrl+C
echo ========================================
echo.

python "26-проект-олимпийский-сервис_web.py"

pause
