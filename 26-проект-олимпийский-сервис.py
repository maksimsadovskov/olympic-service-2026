"""
26‑й мини‑проект: Олимпийский сервис по сбору данных / Olympic Data Collection Service

Цель:
- Создать систему для сбора и анализа данных об олимпийских играх.
- Отслеживать медали, дисквалификации и травмы спортсменов.

Что умеет программа:
1. Добавить медаль (1, 2, 3 место) с датой получения награды.
2. Добавить дисквалификацию спортсмена.
3. Добавить травму (кто получил травму и дальше не выступает).
4. Показать все медали (по видам спорта, странам, датам).
5. Показать все дисквалификации.
6. Показать все травмы.
7. Статистика по странам (количество медалей).
8. Экспорт данных в CSV.
9. Автоматический сбор данных из открытых источников (веб-скрапинг, API, JSON/CSV).

Все данные хранятся в файле SQLite `olympic_data.db` в трёх таблицах:
- `medals` — медали
- `disqualifications` — дисквалификации
- `injuries` — травмы
"""

import sqlite3
import csv
import json
import re
from datetime import datetime

# Попытка импортировать библиотеки для веб-скрапинга
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("⚠ Библиотека 'requests' не установлена. Установи: pip install requests")
    print("   Для автоматического сбора данных рекомендуется установить: pip install requests beautifulsoup4")

try:
    from bs4 import BeautifulSoup
    BEAUTIFULSOUP_AVAILABLE = True
except ImportError:
    BEAUTIFULSOUP_AVAILABLE = False


DB_FILE = "olympic_data.db"


def init_db() -> None:
    """
    Создаёт три таблицы, если их ещё нет:
    - medals: медали (1, 2, 3 место)
    - disqualifications: дисквалификации
    - injuries: травмы
    """
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        
        # Таблица медалей
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS medals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                athlete_name TEXT NOT NULL,
                sport TEXT NOT NULL,
                medal_place INTEGER NOT NULL CHECK (medal_place IN (1, 2, 3)),
                award_date TEXT NOT NULL,
                country TEXT NOT NULL
            )
            """
        )
        
        # Таблица дисквалификаций
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS disqualifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                athlete_name TEXT NOT NULL,
                sport TEXT NOT NULL,
                disqualification_date TEXT NOT NULL,
                reason TEXT
            )
            """
        )
        
        # Таблица травм
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS injuries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                athlete_name TEXT NOT NULL,
                sport TEXT NOT NULL,
                injury_date TEXT NOT NULL,
                injury_description TEXT,
                status TEXT NOT NULL DEFAULT 'inactive' CHECK (status IN ('active', 'inactive'))
            )
            """
        )
        
        conn.commit()
        print("✓ База данных инициализирована / Database initialized")


def add_medal() -> None:
    """
    Добавляет медаль (1, 2, 3 место) с датой получения награды.
    """
    print("\n--- Добавление медали / Adding Medal ---")
    
    athlete_name = input("Имя спортсмена / Athlete name: ").strip()
    if not athlete_name:
        print("❌ Имя спортсмена не может быть пустым.")
        return
    
    sport = input("Вид спорта / Sport: ").strip()
    if not sport:
        print("❌ Вид спорта не может быть пустым.")
        return
    
    medal_place_str = input("Место (1, 2 или 3) / Place (1, 2, or 3): ").strip()
    try:
        medal_place = int(medal_place_str)
        if medal_place not in [1, 2, 3]:
            print("❌ Место должно быть 1, 2 или 3.")
            return
    except ValueError:
        print("❌ Неверный формат места. Используй число: 1, 2 или 3.")
        return
    
    award_date_str = input("Дата получения награды (ГГГГ-ММ-ДД, Enter для 2026-02-10): ").strip()
    if award_date_str:
        try:
            datetime.strptime(award_date_str, "%Y-%m-%d")
            award_date = award_date_str
        except ValueError:
            print("❌ Неверный формат даты. Используй ГГГГ-ММ-ДД.")
            return
    else:
        # По умолчанию используем дату из периода олимпиады 2026 (6-22 февраля)
        award_date = "2026-02-10"
    
    country = input("Страна / Country: ").strip()
    if not country:
        print("❌ Страна не может быть пустой.")
        return
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO medals (athlete_name, sport, medal_place, award_date, country)
            VALUES (?, ?, ?, ?, ?)
            """,
            (athlete_name, sport, medal_place, award_date, country),
        )
        conn.commit()
    
    medal_names = {1: "золото / gold", 2: "серебро / silver", 3: "бронза / bronze"}
    print(f"✓ Медаль добавлена: {athlete_name} — {medal_names[medal_place]} в {sport} ({award_date})")


def add_disqualification() -> None:
    """
    Добавляет дисквалификацию спортсмена.
    """
    print("\n--- Добавление дисквалификации / Adding Disqualification ---")
    
    athlete_name = input("Имя спортсмена / Athlete name: ").strip()
    if not athlete_name:
        print("❌ Имя спортсмена не может быть пустым.")
        return
    
    sport = input("Вид спорта / Sport: ").strip()
    if not sport:
        print("❌ Вид спорта не может быть пустым.")
        return
    
    disqualification_date_str = input("Дата дисквалификации (ГГГГ-ММ-ДД, Enter для 2026-02-10): ").strip()
    if disqualification_date_str:
        try:
            datetime.strptime(disqualification_date_str, "%Y-%m-%d")
            disqualification_date = disqualification_date_str
        except ValueError:
            print("❌ Неверный формат даты. Используй ГГГГ-ММ-ДД.")
            return
    else:
        # По умолчанию используем дату из периода олимпиады 2026 (6-22 февраля)
        disqualification_date = "2026-02-10"
    
    reason = input("Причина дисквалификации (необязательно) / Reason (optional): ").strip() or None
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO disqualifications (athlete_name, sport, disqualification_date, reason)
            VALUES (?, ?, ?, ?)
            """,
            (athlete_name, sport, disqualification_date, reason),
        )
        conn.commit()
    
    print(f"✓ Дисквалификация добавлена: {athlete_name} в {sport} ({disqualification_date})")


def add_injury() -> None:
    """
    Добавляет травму (кто получил травму и дальше не выступает).
    """
    print("\n--- Добавление травмы / Adding Injury ---")
    
    athlete_name = input("Имя спортсмена / Athlete name: ").strip()
    if not athlete_name:
        print("❌ Имя спортсмена не может быть пустым.")
        return
    
    sport = input("Вид спорта / Sport: ").strip()
    if not sport:
        print("❌ Вид спорта не может быть пустым.")
        return
    
    injury_date_str = input("Дата травмы (ГГГГ-ММ-ДД, Enter для 2026-02-10): ").strip()
    if injury_date_str:
        try:
            datetime.strptime(injury_date_str, "%Y-%m-%d")
            injury_date = injury_date_str
        except ValueError:
            print("❌ Неверный формат даты. Используй ГГГГ-ММ-ДД.")
            return
    else:
        # По умолчанию используем дату из периода олимпиады 2026 (6-22 февраля)
        injury_date = "2026-02-10"
    
    injury_description = input("Описание травмы (необязательно) / Injury description (optional): ").strip() or None
    
    # По умолчанию статус 'inactive' (не выступает дальше)
    status = "inactive"
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO injuries (athlete_name, sport, injury_date, injury_description, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (athlete_name, sport, injury_date, injury_description, status),
        )
        conn.commit()
    
    print(f"✓ Травма добавлена: {athlete_name} в {sport} ({injury_date}) — не выступает дальше")


def show_medals() -> None:
    """
    Показывает все медали с возможностью фильтрации.
    """
    print("\n--- Все медали / All Medals ---")
    
    filter_sport = input("Фильтр по виду спорта (Enter для всех) / Filter by sport (Enter for all): ").strip()
    filter_country = input("Фильтр по стране (Enter для всех) / Filter by country (Enter for all): ").strip()
    
    query_parts = []
    params = []
    
    if filter_sport:
        query_parts.append("sport = ?")
        params.append(filter_sport)
    
    if filter_country:
        query_parts.append("country = ?")
        params.append(filter_country)
    
    base_query = "SELECT athlete_name, sport, medal_place, award_date, country FROM medals"
    if query_parts:
        query = f"{base_query} WHERE {' AND '.join(query_parts)} ORDER BY award_date DESC, medal_place"
    else:
        query = f"{base_query} ORDER BY award_date DESC, medal_place"
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
    
    if not rows:
        print("Пока нет медалей / No medals yet.")
        return
    
    medal_names = {1: "🥇 Золото / Gold", 2: "🥈 Серебро / Silver", 3: "🥉 Бронза / Bronze"}
    print("-" * 80)
    for athlete_name, sport, medal_place, award_date, country in rows:
        print(f"{medal_names[medal_place]} | {athlete_name} | {sport} | {country} | {award_date}")
    print("-" * 80)
    print(f"Всего медалей: {len(rows)}")


def show_disqualifications() -> None:
    """
    Показывает все дисквалификации.
    """
    print("\n--- Все дисквалификации / All Disqualifications ---")
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT athlete_name, sport, disqualification_date, reason
            FROM disqualifications
            ORDER BY disqualification_date DESC
            """
        )
        rows = cursor.fetchall()
    
    if not rows:
        print("Пока нет дисквалификаций / No disqualifications yet.")
        return
    
    print("-" * 80)
    for athlete_name, sport, disqualification_date, reason in rows:
        reason_str = f" — {reason}" if reason else ""
        print(f"❌ {athlete_name} | {sport} | {disqualification_date}{reason_str}")
    print("-" * 80)
    print(f"Всего дисквалификаций: {len(rows)}")


def show_injuries() -> None:
    """
    Показывает все травмы (кто получил травму и дальше не выступает).
    """
    print("\n--- Все травмы / All Injuries ---")
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT athlete_name, sport, injury_date, injury_description, status
            FROM injuries
            ORDER BY injury_date DESC
            """
        )
        rows = cursor.fetchall()
    
    if not rows:
        print("Пока нет травм / No injuries yet.")
        return
    
    print("-" * 80)
    for athlete_name, sport, injury_date, injury_description, status in rows:
        desc_str = f" — {injury_description}" if injury_description else ""
        status_str = "не выступает / inactive" if status == "inactive" else "выступает / active"
        print(f"🏥 {athlete_name} | {sport} | {injury_date} | {status_str}{desc_str}")
    print("-" * 80)
    print(f"Всего травм: {len(rows)}")


def show_statistics() -> None:
    """
    Показывает статистику по странам (количество медалей каждого типа).
    """
    print("\n--- Статистика по странам / Statistics by Country ---")
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT 
                country,
                COUNT(CASE WHEN medal_place = 1 THEN 1 END) as gold,
                COUNT(CASE WHEN medal_place = 2 THEN 1 END) as silver,
                COUNT(CASE WHEN medal_place = 3 THEN 1 END) as bronze,
                COUNT(*) as total
            FROM medals
            GROUP BY country
            ORDER BY gold DESC, silver DESC, bronze DESC
            """
        )
        rows = cursor.fetchall()
    
    if not rows:
        print("Пока нет данных для статистики / No data for statistics yet.")
        return
    
    print("-" * 80)


def fetch_live_results(source: str = "official") -> None:
    """
    ЧИСТЫЙ ИНТЕРФЕЙС для будущего «живого» обновления данных.

    Сейчас это заглушка (stub), без реального запроса к внешним API.
    Идея такая:
    - В будущем сюда добавим код, который:
      1) ходит в внешний сервис (официальный API олимпиад, спортивный API и т.п.),
      2) получает актуальные результаты,
      3) обновляет таблицы medals / disqualifications / injuries.

    Важно:
    - Эта функция НЕ спрашивает ничего через input().
      Её вызывают другие части программы, передавая тип источника.
    """
    print("\n--- Обновление данных из внешних источников / Fetch live results ---")
    print("ℹ Сейчас это только интерфейс. Реальный запрос к API ещё не реализован.")
    print(f"   source = {source!r}")
    print("   В будущем здесь будет вызов к реальному внешнему API и обновление базы.\n")
    print(f"{'Страна / Country':<20} {'🥇':<5} {'🥈':<5} {'🥉':<5} {'Всего / Total':<10}")
    print("-" * 80)
    for country, gold, silver, bronze, total in rows:
        print(f"{country:<20} {gold:<5} {silver:<5} {bronze:<5} {total:<10}")
    print("-" * 80)


def collect_from_api() -> None:
    """
    Собирает данные из публичных API и официальных источников о зимней олимпиаде в Италии.
    """
    if not REQUESTS_AVAILABLE:
        print("❌ Для работы с API нужна библиотека 'requests'.")
        print("   Установи: pip install requests")
        return
    
    print("\n--- Автоматический сбор данных о Зимней Олимпиаде в Италии / Winter Olympics Italy Data Collection ---")
    print("Доступные источники / Available sources:")
    print("1. (ПЛАН) Официальный / сторонний API с результатами  → fetch_live_results('official')")
    print("2. (ПЛАН) Новости / травмы                             → fetch_live_results('news')")
    print("3. (ПЛАН) Wikipedia / энциклопедия                     → fetch_live_results('wikipedia')")
    
    source = input("Выбери источник (1, 2 или 3) / Choose source (1, 2, or 3): ").strip()
    
    if source == "1":
        # Пока просто вызываем единый интерфейс.
        fetch_live_results(source="official")
    
    elif source == "2":
        # В будущем здесь будет логика обновления новостей/травм из внешних источников.
        fetch_live_results(source="news")
    
    elif source == "3":
        # В будущем — интеграция с Wikipedia / энциклопедическими данными.
        fetch_live_results(source="wikipedia")


def collect_from_web() -> None:
    """
    Собирает данные с веб-страниц о зимней олимпиаде (парсинг HTML).
    """
    if not REQUESTS_AVAILABLE or not BEAUTIFULSOUP_AVAILABLE:
        print("❌ Для веб-скрапинга нужны библиотеки 'requests' и 'beautifulsoup4'.")
        print("   Установи: pip install requests beautifulsoup4")
        return
    
    print("\n--- Парсинг веб-страниц о Зимней Олимпиаде / Web Scraping Winter Olympics ---")
    print("\nДоступные варианты / Available options:")
    print("1. Парсинг официального сайта Olympics.com (медали и результаты)")
    print("2. Парсинг новостных сайтов (дисквалификации, травмы)")
    print("3. Ввести свой URL для парсинга")
    
    choice = input("Выбери вариант (1, 2 или 3) / Choose option (1, 2, or 3): ").strip()
    
    if choice == "1":
        # Парсинг Olympics.com
        print("\n📡 Парсинг официального сайта Olympics.com...")
        url = "https://www.olympics.com/ru/olympic-games/milan-cortina-2026/results"
        
        print(f"🔗 URL: {url}")
        print("⚠ Внимание: Сайт может использовать динамическую загрузку (JavaScript)")
        print("   Для полного парсинга может понадобиться Selenium или аналогичные инструменты.")
        
        try:
            response = requests.get(url, timeout=15, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Поиск таблиц с результатами
            tables = soup.find_all('table')
            print(f"✓ Найдено таблиц на странице: {len(tables)}")
            
            # Поиск элементов с медалями
            medal_keywords = ['medal', 'gold', 'silver', 'bronze', 'медаль', 'золото', 'серебро', 'бронза']
            found_elements = []
            
            for keyword in medal_keywords:
                elements = soup.find_all(string=lambda text: text and keyword.lower() in text.lower())
                found_elements.extend(elements[:5])  # Ограничиваем количество
            
            if found_elements:
                print(f"✓ Найдено элементов, связанных с медалями: {len(found_elements)}")
                print("   Примеры найденного текста:")
                for i, elem in enumerate(found_elements[:3], 1):
                    text = str(elem).strip()[:100]
                    print(f"   {i}. {text}...")
            
            print("\n💡 Для извлечения конкретных данных:")
            print("   1. Открой страницу в браузере")
            print("   2. Изучи структуру HTML (F12 → Elements)")
            print("   3. Найди классы/теги с результатами")
            print("   4. Адаптируй код парсинга под найденную структуру")
        
        except requests.RequestException as e:
            print(f"❌ Ошибка при загрузке страницы: {e}")
        except Exception as e:
            print(f"❌ Ошибка при парсинге: {e}")
    
    elif choice == "2":
        # Парсинг новостных сайтов
        print("\n📡 Парсинг новостных сайтов о дисквалификациях и травмах...")
        
        news_sites = [
            "https://www.sports.ru/olympic/",
            "https://www.championat.com/olympic/",
            "https://russian.rt.com/sport"
        ]
        
        print("🔍 Рекомендуемые источники:")
        for site in news_sites:
            print(f"   - {site}")
        
        print("\n⚠ Внимание: Парсинг новостных сайтов требует:")
        print("   1. Изучения структуры каждого конкретного сайта")
        print("   2. Соблюдения правил использования (robots.txt)")
        print("   3. Возможно, потребуется авторизация или обход защиты от ботов")
        
        print("\n💡 Альтернатива: Используй RSS-ленты новостей")
        print("   Например: https://www.sports.ru/rss/olympic/")
        
    elif choice == "3":
        # Пользовательский URL
        url = input("Введите URL / Enter URL: ").strip()
        if not url:
            print("❌ URL не может быть пустым.")
            return
        
        print(f"\n📡 Загрузка страницы: {url}...")
        try:
            response = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            tables = soup.find_all('table')
            print(f"✓ Найдено таблиц на странице: {len(tables)}")
            
            # Поиск потенциально полезных элементов
            links = soup.find_all('a', href=True)
            print(f"✓ Найдено ссылок: {len(links)}")
            
            # Поиск текста, связанного с олимпиадой
            olympic_keywords = ['олимпиада', 'olympic', 'медаль', 'medal', 'спортсмен', 'athlete']
            found_text = []
            
            for keyword in olympic_keywords:
                elements = soup.find_all(string=lambda text: text and keyword.lower() in text.lower())
                found_text.extend(elements[:3])
            
            if found_text:
                print(f"✓ Найдено элементов, связанных с олимпиадой: {len(found_text)}")
                print("   Примеры:")
                for i, elem in enumerate(found_text[:3], 1):
                    text = str(elem).strip()[:80]
                    print(f"   {i}. {text}...")
            
            print("\n💡 Для извлечения данных:")
            print("   1. Изучи структуру HTML страницы (F12 в браузере)")
            print("   2. Найди нужные элементы (таблицы, div с результатами)")
            print("   3. Адаптируй код парсинга под структуру")
        
        except requests.RequestException as e:
            print(f"❌ Ошибка при загрузке страницы: {e}")
        except Exception as e:
            print(f"❌ Ошибка при парсинге: {e}")


def import_from_json() -> None:
    """
    Импортирует данные из JSON файла.
    """
    print("\n--- Импорт данных из JSON / Import from JSON ---")
    filename = input("Имя JSON файла / JSON filename: ").strip()
    if not filename:
        print("❌ Имя файла не может быть пустым.")
        return
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        added = 0
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            
            # Импорт медалей
            for medal in data.get("medals", []):
                try:
                    cursor.execute(
                        "INSERT INTO medals (athlete_name, sport, medal_place, award_date, country) VALUES (?, ?, ?, ?, ?)",
                        (medal.get("athlete_name"), medal.get("sport"), medal.get("medal_place"),
                         medal.get("award_date"), medal.get("country"))
                    )
                    added += 1
                except (sqlite3.IntegrityError, KeyError, TypeError):
                    pass
            
            # Импорт дисквалификаций
            for dq in data.get("disqualifications", []):
                try:
                    cursor.execute(
                        "INSERT INTO disqualifications (athlete_name, sport, disqualification_date, reason) VALUES (?, ?, ?, ?)",
                        (dq.get("athlete_name"), dq.get("sport"), dq.get("disqualification_date"), dq.get("reason"))
                    )
                    added += 1
                except (sqlite3.IntegrityError, KeyError, TypeError):
                    pass
            
            # Импорт травм
            for injury in data.get("injuries", []):
                try:
                    cursor.execute(
                        "INSERT INTO injuries (athlete_name, sport, injury_date, injury_description, status) VALUES (?, ?, ?, ?, ?)",
                        (injury.get("athlete_name"), injury.get("sport"), injury.get("injury_date"),
                         injury.get("injury_description"), injury.get("status", "inactive"))
                    )
                    added += 1
                except (sqlite3.IntegrityError, KeyError, TypeError):
                    pass
            
            conn.commit()
        
        print(f"✓ Импортировано записей из JSON: {added}")
        print("\n💡 Формат JSON файла должен быть:")
        print('   {"medals": [{"athlete_name": "...", "sport": "...", ...}], ...}')
    
    except FileNotFoundError:
        print(f"❌ Файл '{filename}' не найден.")
    except json.JSONDecodeError:
        print(f"❌ Ошибка парсинга JSON в файле '{filename}'.")
    except Exception as e:
        print(f"❌ Ошибка при импорте: {e}")


def auto_collect_menu() -> None:
    """
    Меню автоматического сбора данных.
    """
    print("\n--- Автоматический сбор данных / Auto Data Collection ---")
    print("1. Собрать из API (публичные API)")
    print("2. Собрать с веб-страниц (парсинг HTML)")
    print("3. Импортировать из JSON файла")
    print("4. Импортировать из CSV файла")
    print("0. Назад")
    
    choice = input("Выбери пункт / Choose option: ").strip()
    
    if choice == "1":
        collect_from_api()
    elif choice == "2":
        collect_from_web()
    elif choice == "3":
        import_from_json()
    elif choice == "4":
        print("\n💡 Для импорта из CSV используй стандартные инструменты Python (csv.reader)")
        print("   Или экспортируй данные из программы и отредактируй в Excel/LibreOffice")
    elif choice == "0":
        return
    else:
        print("Неизвестный пункт меню.")


def export_to_csv() -> None:
    """
    Экспортирует данные в CSV файлы (отдельно для медалей, дисквалификаций и травм).
    """
    print("\n--- Экспорт в CSV / Export to CSV ---")
    
    export_type = input("Что экспортировать? (1=медали, 2=дисквалификации, 3=травмы, 4=всё) / What to export? (1=medals, 2=disqualifications, 3=injuries, 4=all): ").strip()
    
    if export_type == "1" or export_type == "4":
        filename = "olympic_medals_export.csv"
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT athlete_name, sport, medal_place, award_date, country FROM medals ORDER BY award_date DESC")
            rows = cursor.fetchall()
        
        if rows:
            with open(filename, "w", encoding="utf-8", newline="") as csvfile:
                writer = csv.writer(csvfile, delimiter=';')
                writer.writerow(["athlete_name", "sport", "medal_place", "award_date", "country"])
                writer.writerows(rows)
            print(f"✓ Медали экспортированы в '{filename}' ({len(rows)} записей)")
        else:
            print("Нет медалей для экспорта / No medals to export")
    
    if export_type == "2" or export_type == "4":
        filename = "olympic_disqualifications_export.csv"
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT athlete_name, sport, disqualification_date, reason FROM disqualifications ORDER BY disqualification_date DESC")
            rows = cursor.fetchall()
        
        if rows:
            with open(filename, "w", encoding="utf-8", newline="") as csvfile:
                writer = csv.writer(csvfile, delimiter=';')
                writer.writerow(["athlete_name", "sport", "disqualification_date", "reason"])
                writer.writerows(rows)
            print(f"✓ Дисквалификации экспортированы в '{filename}' ({len(rows)} записей)")
        else:
            print("Нет дисквалификаций для экспорта / No disqualifications to export")
    
    if export_type == "3" or export_type == "4":
        filename = "olympic_injuries_export.csv"
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT athlete_name, sport, injury_date, injury_description, status FROM injuries ORDER BY injury_date DESC")
            rows = cursor.fetchall()
        
        if rows:
            with open(filename, "w", encoding="utf-8", newline="") as csvfile:
                writer = csv.writer(csvfile, delimiter=';')
                writer.writerow(["athlete_name", "sport", "injury_date", "injury_description", "status"])
                writer.writerows(rows)
            print(f"✓ Травмы экспортированы в '{filename}' ({len(rows)} записей)")
        else:
            print("Нет травм для экспорта / No injuries to export")


def main() -> None:
    """
    Главное меню программы.
    """
    init_db()
    
    MENU = """
=============== ОЛИМПИЙСКИЙ СЕРВИС ===============
1. Добавить медаль (1, 2, 3 место)
2. Добавить дисквалификацию
3. Добавить травму (не выступает дальше)
4. Показать все медали
5. Показать все дисквалификации
6. Показать все травмы
7. Статистика по странам
8. Экспорт в CSV
9. Автоматический сбор данных (API, веб, JSON)
0. Выход
===================================================
Выбери пункт меню: """
    
    while True:
        choice = input(MENU).strip()
        
        if choice == "1":
            add_medal()
        elif choice == "2":
            add_disqualification()
        elif choice == "3":
            add_injury()
        elif choice == "4":
            show_medals()
        elif choice == "5":
            show_disqualifications()
        elif choice == "6":
            show_injuries()
        elif choice == "7":
            show_statistics()
        elif choice == "8":
            export_to_csv()
        elif choice == "9":
            auto_collect_menu()
        elif choice == "0":
            print("Выход из олимпийского сервиса.")
            break
        else:
            print("Неизвестный пункт меню. Попробуй ещё раз.")


if __name__ == "__main__":
    main()
