@echo off
chcp 65001 >nul
cd /d "%~dp0"
cd ..

echo Перемещение файлов в папку "олимпиада 2026"...
echo.

if exist "26-проект-олимпийский-сервис.py" (
    move "26-проект-олимпийский-сервис.py" "олимпиада 2026\" && echo [OK] Перемещён: 26-проект-олимпийский-сервис.py
)
if exist "26-проект-олимпийский-сервис_web.py" (
    move "26-проект-олимпийский-сервис_web.py" "олимпиада 2026\" && echo [OK] Перемещён: 26-проект-олимпийский-сервис_web.py
)
if exist "26-проект-олимпийский-сервис_просмотр.py" (
    move "26-проект-олимпийский-сервис_просмотр.py" "олимпиада 2026\" && echo [OK] Перемещён: 26-проект-олимпийский-сервис_просмотр.py
)
if exist "26-проект-олимпийский-сервис_очистка.py" (
    move "26-проект-олимпийский-сервис_очистка.py" "олимпиада 2026\" && echo [OK] Перемещён: 26-проект-олимпийский-сервис_очистка.py
)
if exist "olympic_data_example.json" (
    move "olympic_data_example.json" "олимпиада 2026\" && echo [OK] Перемещён: olympic_data_example.json
)
if exist "requirements_olympic.txt" (
    move "requirements_olympic.txt" "олимпиада 2026\" && echo [OK] Перемещён: requirements_olympic.txt
)
if exist "olympic_data.db" (
    move "olympic_data.db" "олимпиада 2026\" && echo [OK] Перемещён: olympic_data.db
)
if exist "запуск_веб_сервера.bat" (
    move "запуск_веб_сервера.bat" "олимпиада 2026\" && echo [OK] Перемещён: запуск_веб_сервера.bat
)
if exist "README_веб-интерфейс.md" (
    move "README_веб-интерфейс.md" "олимпиада 2026\" && echo [OK] Перемещён: README_веб-интерфейс.md
)
if exist "ИНСТРУКЦИЯ_ЗАПУСК_ВЕБ.md" (
    move "ИНСТРУКЦИЯ_ЗАПУСК_ВЕБ.md" "олимпиада 2026\" && echo [OK] Перемещён: ИНСТРУКЦИЯ_ЗАПУСК_ВЕБ.md
)
if exist "templates" (
    move "templates" "олимпиада 2026\" && echo [OK] Перемещена папка: templates
)

echo.
echo ========================================
echo Готово! Все файлы перемещены в папку "олимпиада 2026"
echo ========================================
pause
