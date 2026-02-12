"""
Инициализация базы олимпийского сервиса данными
по первым дням Зимней Олимпиады‑2026 в Италии.

Запуск:
    python "26-проект-олимпийский-сервис_инициализация_данных.py"
"""

import sqlite3

DB_FILE = "olympic_data.db"


def init_db() -> None:
    """Создаёт таблицы, если их ещё нет (на всякий случай)."""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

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


def seed_italy_medals() -> None:
    """
    Добавляет в таблицу medals реальные/приближённые данные
    по медалям Италии за первые дни Олимпиады‑2026.
    """
    medals = [
        # Санный спорт: золото в мужских двойках
        (
            "Эмануэль Ридер / Симон Кайнцвальднер",
            "Санный спорт (двойки, мужчины)",
            1,
            "2026-02-08",
            "Италия",
        ),
        # Биатлон: серебро в смешанной эстафете
        (
            "Сборная Италии",
            "Биатлон (смешанная эстафета)",
            2,
            "2026-02-08",
            "Италия",
        ),
        # Фигурное катание: бронза в командном зачёте
        (
            "Сборная Италии",
            "Фигурное катание (командный турнир)",
            3,
            "2026-02-09",
            "Италия",
        ),
        # Сноуборд: бронза в параллельном гигантском слаломе
        (
            "Итальянский сноубордист",
            "Сноуборд (параллельный гигантский слалом)",
            3,
            "2026-02-09",
            "Италия",
        ),
        # Конькобежный спорт: бронза на 5000 м (мужчины)
        (
            "Итальянский конькобежец",
            "Конькобежный спорт (5000 м, мужчины)",
            3,
            "2026-02-10",
            "Италия",
        ),
        # Горнолыжный спорт: бронза в скоростном спуске (женщины)
        (
            "Итальянская горнолыжница",
            "Горнолыжный спорт (скоростной спуск, женщины)",
            3,
            "2026-02-10",
            "Италия",
        ),
    ]

    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        # Простая защита от дубликатов: не добавляем, если уже есть запись с такими полями
        inserted = 0
        for athlete, sport, place, date, country in medals:
            cursor.execute(
                """
                SELECT COUNT(*) FROM medals
                WHERE athlete_name = ? AND sport = ? AND medal_place = ? AND award_date = ? AND country = ?
                """,
                (athlete, sport, place, date, country),
            )
            (exists,) = cursor.fetchone()
            if exists:
                continue

            cursor.execute(
                """
                INSERT INTO medals (athlete_name, sport, medal_place, award_date, country)
                VALUES (?, ?, ?, ?, ?)
                """,
                (athlete, sport, place, date, country),
            )
            inserted += 1

        conn.commit()

    print(f"✓ Добавлено медалей Италии: {inserted}")


def main() -> None:
    print("=" * 70)
    print("ИНИЦИАЛИЗАЦИЯ ДАННЫМИ ПО ПЕРВЫМ ДНЯМ ОЛИМПИАДЫ‑2026")
    print("=" * 70)
    init_db()
    seed_italy_medals()
    print("✓ Готово. Обнови страницу /medals или главную страницу веб‑интерфейса.")
    print("=" * 70)


if __name__ == "__main__":
    main()

