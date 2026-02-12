"""
Скрипт для очистки старых данных из базы данных олимпийского сервиса.
Удаляет записи с датами до 2026 года (старые тестовые данные).
"""

import sqlite3

DB_FILE = "olympic_data.db"

print("=" * 80)
print("ОЧИСТКА СТАРЫХ ДАННЫХ ИЗ БАЗЫ")
print("=" * 80)
print()

try:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Показываем текущие данные
    print("Текущие данные в базе:")
    print("-" * 80)
    
    cursor.execute("SELECT COUNT(*) FROM medals")
    medals_count = cursor.fetchone()[0]
    print(f"Медалей: {medals_count}")
    
    cursor.execute("SELECT COUNT(*) FROM disqualifications")
    dq_count = cursor.fetchone()[0]
    print(f"Дисквалификаций: {dq_count}")
    
    cursor.execute("SELECT COUNT(*) FROM injuries")
    injuries_count = cursor.fetchone()[0]
    print(f"Травм: {injuries_count}")
    
    print()
    
    # Показываем старые записи (до 2026 года)
    print("Старые записи (до 2026 года):")
    print("-" * 80)
    
    cursor.execute("""
        SELECT athlete_name, sport, medal_place, award_date, country 
        FROM medals 
        WHERE award_date < '2026-01-01'
        ORDER BY award_date
    """)
    old_medals = cursor.fetchall()
    
    if old_medals:
        print(f"Старых медалей: {len(old_medals)}")
        for medal in old_medals:
            print(f"  - {medal[0]} | {medal[1]} | {medal[4]} | {medal[3]}")
    else:
        print("Старых медалей нет")
    
    cursor.execute("""
        SELECT athlete_name, sport, disqualification_date 
        FROM disqualifications 
        WHERE disqualification_date < '2026-01-01'
    """)
    old_dq = cursor.fetchall()
    
    if old_dq:
        print(f"\nСтарых дисквалификаций: {len(old_dq)}")
        for dq in old_dq:
            print(f"  - {dq[0]} | {dq[1]} | {dq[2]}")
    else:
        print("\nСтарых дисквалификаций нет")
    
    cursor.execute("""
        SELECT athlete_name, sport, injury_date 
        FROM injuries 
        WHERE injury_date < '2026-01-01'
    """)
    old_injuries = cursor.fetchall()
    
    if old_injuries:
        print(f"\nСтарых травм: {len(old_injuries)}")
        for injury in old_injuries:
            print(f"  - {injury[0]} | {injury[1]} | {injury[2]}")
    else:
        print("\nСтарых травм нет")
    
    print()
    print("=" * 80)
    
    # Спрашиваем подтверждение
    if old_medals or old_dq or old_injuries:
        total_old = len(old_medals) + len(old_dq) + len(old_injuries)
        print(f"\nНайдено {total_old} старых записей (до 2026 года)")
        print("Удалить их? (да/нет): ", end="")
        
        answer = input().strip().lower()
        
        if answer in ['да', 'yes', 'y', 'д']:
            deleted = 0
            
            # Удаляем старые медали
            cursor.execute("DELETE FROM medals WHERE award_date < '2026-01-01'")
            deleted += cursor.rowcount
            
            # Удаляем старые дисквалификации
            cursor.execute("DELETE FROM disqualifications WHERE disqualification_date < '2026-01-01'")
            deleted += cursor.rowcount
            
            # Удаляем старые травмы
            cursor.execute("DELETE FROM injuries WHERE injury_date < '2026-01-01'")
            deleted += cursor.rowcount
            
            conn.commit()
            
            print(f"\n✓ Удалено записей: {deleted}")
            print("✓ База данных очищена от старых данных")
        else:
            print("\n✗ Удаление отменено")
    else:
        print("\n✓ Старых записей не найдено. База данных в порядке!")
    
    # Показываем оставшиеся данные
    print()
    print("=" * 80)
    print("Текущие данные в базе (после очистки):")
    print("-" * 80)
    
    cursor.execute("SELECT COUNT(*) FROM medals")
    medals_count = cursor.fetchone()[0]
    print(f"Медалей: {medals_count}")
    
    cursor.execute("SELECT COUNT(*) FROM disqualifications")
    dq_count = cursor.fetchone()[0]
    print(f"Дисквалификаций: {dq_count}")
    
    cursor.execute("SELECT COUNT(*) FROM injuries")
    injuries_count = cursor.fetchone()[0]
    print(f"Травм: {injuries_count}")
    
    if medals_count > 0:
        print("\nМедали в базе:")
        cursor.execute("SELECT athlete_name, sport, medal_place, award_date, country FROM medals ORDER BY award_date DESC")
        for medal in cursor.fetchall():
            place = {1: "🥇 Золото", 2: "🥈 Серебро", 3: "🥉 Бронза"}.get(medal[2], medal[2])
            print(f"  - {medal[0]} | {medal[1]} | {place} | {medal[4]} | {medal[3]}")
    
    print()
    print("=" * 80)
    print("✓ Готово!")
    print("=" * 80)

    conn.close()

except sqlite3.OperationalError as e:
    print(f"\n❌ Ошибка при работе с базой данных: {e}")
    print("   Возможно, база данных ещё не создана.")
except Exception as e:
    print(f"\n❌ Неожиданная ошибка: {e}")
