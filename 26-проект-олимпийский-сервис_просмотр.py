"""
Скрипт для просмотра содержимого базы данных олимпийского сервиса.
Показывает все таблицы: медали, дисквалификации, травмы.
"""

import sqlite3

DB_FILE = "olympic_data.db"

try:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    print("=" * 80)
    print("ПРОСМОТР БАЗЫ ДАННЫХ ОЛИМПИЙСКОГО СЕРВИСА")
    print("=" * 80)

    # Проверяем наличие таблиц
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    
    if not tables:
        print("\n❌ База данных пуста или не создана.")
        print("   Сначала запусти: python 26-проект-олимпийский-сервис.py")
        conn.close()
        exit()

    print(f"\nНайдено таблиц / Tables found: {len(tables)}")
    for table in tables:
        print(f"  - {table[0]}")

    # МЕДАЛИ
    print("\n" + "=" * 80)
    print("МЕДАЛИ / MEDALS")
    print("=" * 80)
    cursor.execute("SELECT athlete_name, sport, medal_place, award_date, country FROM medals ORDER BY award_date DESC")
    medals = cursor.fetchall()
    
    if not medals:
        print("  Пока нет медалей / No medals yet.")
    else:
        medal_names = {1: "🥇 Золото / Gold", 2: "🥈 Серебро / Silver", 3: "🥉 Бронза / Bronze"}
        for i, (athlete_name, sport, medal_place, award_date, country) in enumerate(medals, 1):
            print(f"  [{i}] {medal_names[medal_place]} | {athlete_name} | {sport} | {country} | {award_date}")
        print(f"\n  Всего медалей: {len(medals)}")

    # ДИСКВАЛИФИКАЦИИ
    print("\n" + "=" * 80)
    print("ДИСКВАЛИФИКАЦИИ / DISQUALIFICATIONS")
    print("=" * 80)
    cursor.execute("SELECT athlete_name, sport, disqualification_date, reason FROM disqualifications ORDER BY disqualification_date DESC")
    disqualifications = cursor.fetchall()
    
    if not disqualifications:
        print("  Пока нет дисквалификаций / No disqualifications yet.")
    else:
        for i, (athlete_name, sport, disqualification_date, reason) in enumerate(disqualifications, 1):
            reason_str = f" — {reason}" if reason else ""
            print(f"  [{i}] ❌ {athlete_name} | {sport} | {disqualification_date}{reason_str}")
        print(f"\n  Всего дисквалификаций: {len(disqualifications)}")

    # ТРАВМЫ
    print("\n" + "=" * 80)
    print("ТРАВМЫ / INJURIES")
    print("=" * 80)
    cursor.execute("SELECT athlete_name, sport, injury_date, injury_description, status FROM injuries ORDER BY injury_date DESC")
    injuries = cursor.fetchall()
    
    if not injuries:
        print("  Пока нет травм / No injuries yet.")
    else:
        for i, (athlete_name, sport, injury_date, injury_description, status) in enumerate(injuries, 1):
            desc_str = f" — {injury_description}" if injury_description else ""
            status_str = "не выступает / inactive" if status == "inactive" else "выступает / active"
            print(f"  [{i}] 🏥 {athlete_name} | {sport} | {injury_date} | {status_str}{desc_str}")
        print(f"\n  Всего травм: {len(injuries)}")

    # СТАТИСТИКА
    print("\n" + "=" * 80)
    print("СТАТИСТИКА ПО СТРАНАМ / STATISTICS BY COUNTRY")
    print("=" * 80)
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
    stats = cursor.fetchall()
    
    if not stats:
        print("  Нет данных для статистики / No data for statistics.")
    else:
        print(f"{'Страна / Country':<20} {'🥇':<5} {'🥈':<5} {'🥉':<5} {'Всего / Total':<10}")
        print("-" * 80)
        for country, gold, silver, bronze, total in stats:
            print(f"{country:<20} {gold:<5} {silver:<5} {bronze:<5} {total:<10}")

    print("\n" + "=" * 80)
    print("✓ Просмотр завершён / View completed")
    print("=" * 80)

    conn.close()

except sqlite3.OperationalError as e:
    print(f"\n❌ Ошибка при работе с базой данных: {e}")
    print("   Возможно, база данных ещё не создана.")
    print("   Сначала запусти: python 26-проект-олимпийский-сервис.py")
except Exception as e:
    print(f"\n❌ Неожиданная ошибка / Unexpected error: {e}")
