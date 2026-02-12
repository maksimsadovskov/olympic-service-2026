"""
Веб-интерфейс для Олимпийского сервиса
Использует Flask для создания веб-приложения
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, send_from_directory
import sqlite3
from datetime import datetime
import os

BASE_DIR = os.path.dirname(__file__)

app = Flask(__name__)
app.secret_key = 'olympic_secret_key_2025'  # Для flash сообщений

DB_FILE = "olympic_data.db"


def init_db():
    """Инициализация базы данных"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                athlete_name TEXT NOT NULL,
                sport TEXT NOT NULL,
                medal_place INTEGER NOT NULL CHECK (medal_place IN (1, 2, 3)),
                award_date TEXT NOT NULL,
                country TEXT NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS disqualifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                athlete_name TEXT NOT NULL,
                sport TEXT NOT NULL,
                disqualification_date TEXT NOT NULL,
                reason TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS injuries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                athlete_name TEXT NOT NULL,
                sport TEXT NOT NULL,
                injury_date TEXT NOT NULL,
                injury_description TEXT,
                status TEXT NOT NULL DEFAULT 'inactive' CHECK (status IN ('active', 'inactive'))
            )
        """)
        
        conn.commit()


@app.route("/logo")
def logo():
    """Отдаёт логотип Олимпиады (image.png), лежащий в папке проекта."""
    return send_from_directory(BASE_DIR, "image.png")


@app.route('/')
def index():
    """Главная страница с краткой статистикой"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        
        # Получаем статистику
        cursor.execute("SELECT COUNT(*) FROM medals")
        total_medals = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM disqualifications")
        total_dq = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM injuries")
        total_injuries = cursor.fetchone()[0]
        
        # Последние 5 медалей
        cursor.execute("""
            SELECT athlete_name, sport, medal_place, award_date, country 
            FROM medals 
            ORDER BY award_date DESC, medal_place
            LIMIT 5
        """)
        recent_medals = cursor.fetchall()
        
        # Статистика по странам (топ-5)
        cursor.execute("""
            SELECT 
                country,
                COUNT(CASE WHEN medal_place = 1 THEN 1 END) as gold,
                COUNT(CASE WHEN medal_place = 2 THEN 1 END) as silver,
                COUNT(CASE WHEN medal_place = 3 THEN 1 END) as bronze,
                COUNT(*) as total
            FROM medals
            GROUP BY country
            ORDER BY gold DESC, silver DESC, bronze DESC
            LIMIT 5
        """)
        top_countries = cursor.fetchall()
    
    return render_template('index.html', 
                         total_medals=total_medals,
                         total_dq=total_dq,
                         total_injuries=total_injuries,
                         recent_medals=recent_medals,
                         top_countries=top_countries)


@app.route('/medals')
def medals():
    """Страница с медалями"""
    # Получаем фильтры из URL (опционально)
    filter_sport = request.args.get('sport', '').strip()
    filter_country = request.args.get('country', '').strip()
    
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        
        # Формируем запрос с фильтрами
        query_parts = []
        params = []
        
        if filter_sport:
            query_parts.append("sport = ?")
            params.append(filter_sport)
        
        if filter_country:
            query_parts.append("country = ?")
            params.append(filter_country)
        
        base_query = """
            SELECT athlete_name, sport, medal_place, award_date, country 
            FROM medals
        """
        
        if query_parts:
            query = base_query + " WHERE " + " AND ".join(query_parts) + " ORDER BY award_date DESC, medal_place"
        else:
            query = base_query + " ORDER BY award_date DESC, medal_place"
        
        cursor.execute(query, tuple(params))
        medals_data = cursor.fetchall()
        
        # Получаем список всех видов спорта и стран для фильтров
        cursor.execute("SELECT DISTINCT sport FROM medals ORDER BY sport")
        sports = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT DISTINCT country FROM medals ORDER BY country")
        countries = [row[0] for row in cursor.fetchall()]
    
    return render_template('medals.html', medals=medals_data, sports=sports, countries=countries, 
                         filter_sport=filter_sport, filter_country=filter_country)


@app.route('/disqualifications')
def disqualifications():
    """Страница с дисквалификациями"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT athlete_name, sport, disqualification_date, reason 
            FROM disqualifications 
            ORDER BY disqualification_date DESC
        """)
        dq_data = cursor.fetchall()
    
    return render_template('disqualifications.html', disqualifications=dq_data)


@app.route('/injuries')
def injuries():
    """Страница с травмами"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT athlete_name, sport, injury_date, injury_description, status 
            FROM injuries 
            ORDER BY injury_date DESC
        """)
        injuries_data = cursor.fetchall()
    
    return render_template('injuries.html', injuries=injuries_data)


@app.route('/statistics')
def statistics():
    """Страница со статистикой"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                country,
                COUNT(CASE WHEN medal_place = 1 THEN 1 END) as gold,
                COUNT(CASE WHEN medal_place = 2 THEN 1 END) as silver,
                COUNT(CASE WHEN medal_place = 3 THEN 1 END) as bronze,
                COUNT(*) as total
            FROM medals
            GROUP BY country
            ORDER BY gold DESC, silver DESC, bronze DESC
        """)
        stats = cursor.fetchall()
    
    return render_template('statistics.html', stats=stats)


@app.route('/add_medal', methods=['GET', 'POST'])
def add_medal():
    """Добавление медали"""
    if request.method == 'POST':
        athlete_name = request.form.get('athlete_name', '').strip()
        sport = request.form.get('sport', '').strip()
        medal_place = request.form.get('medal_place', '').strip()
        award_date = request.form.get('award_date', '').strip()
        country = request.form.get('country', '').strip()
        
        if not all([athlete_name, sport, medal_place, award_date, country]):
            flash('Все поля обязательны для заполнения!', 'error')
            return redirect(url_for('add_medal'))
        
        try:
            medal_place = int(medal_place)
            if medal_place not in [1, 2, 3]:
                flash('Место должно быть 1, 2 или 3!', 'error')
                return redirect(url_for('add_medal'))
        except ValueError:
            flash('Место должно быть числом!', 'error')
            return redirect(url_for('add_medal'))
        
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO medals (athlete_name, sport, medal_place, award_date, country)
                VALUES (?, ?, ?, ?, ?)
            """, (athlete_name, sport, medal_place, award_date, country))
            conn.commit()
        
        flash(f'Медаль добавлена: {athlete_name}!', 'success')
        return redirect(url_for('medals'))
    
    return render_template('add_medal.html')


@app.route('/add_disqualification', methods=['GET', 'POST'])
def add_disqualification():
    """Добавление дисквалификации"""
    if request.method == 'POST':
        athlete_name = request.form.get('athlete_name', '').strip()
        sport = request.form.get('sport', '').strip()
        disqualification_date = request.form.get('disqualification_date', '').strip()
        reason = request.form.get('reason', '').strip() or None
        
        if not all([athlete_name, sport, disqualification_date]):
            flash('Имя, вид спорта и дата обязательны!', 'error')
            return redirect(url_for('add_disqualification'))
        
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO disqualifications (athlete_name, sport, disqualification_date, reason)
                VALUES (?, ?, ?, ?)
            """, (athlete_name, sport, disqualification_date, reason))
            conn.commit()
        
        flash(f'Дисквалификация добавлена: {athlete_name}!', 'success')
        return redirect(url_for('disqualifications'))
    
    return render_template('add_disqualification.html')


@app.route('/add_injury', methods=['GET', 'POST'])
def add_injury():
    """Добавление травмы"""
    if request.method == 'POST':
        athlete_name = request.form.get('athlete_name', '').strip()
        sport = request.form.get('sport', '').strip()
        injury_date = request.form.get('injury_date', '').strip()
        injury_description = request.form.get('injury_description', '').strip() or None
        
        if not all([athlete_name, sport, injury_date]):
            flash('Имя, вид спорта и дата обязательны!', 'error')
            return redirect(url_for('add_injury'))
        
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO injuries (athlete_name, sport, injury_date, injury_description, status)
                VALUES (?, ?, ?, ?, ?)
            """, (athlete_name, sport, injury_date, injury_description, 'inactive'))
            conn.commit()
        
        flash(f'Травма добавлена: {athlete_name}!', 'success')
        return redirect(url_for('injuries'))
    
    return render_template('add_injury.html')


@app.route('/api/stats')
def api_stats():
    """API endpoint для статистики (JSON)"""
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()
        
        # Общая статистика
        cursor.execute("SELECT COUNT(*) FROM medals")
        total_medals = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM disqualifications")
        total_dq = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM injuries")
        total_injuries = cursor.fetchone()[0]
        
        # Статистика по странам
        cursor.execute("""
            SELECT 
                country,
                COUNT(CASE WHEN medal_place = 1 THEN 1 END) as gold,
                COUNT(CASE WHEN medal_place = 2 THEN 1 END) as silver,
                COUNT(CASE WHEN medal_place = 3 THEN 1 END) as bronze,
                COUNT(*) as total
            FROM medals
            GROUP BY country
            ORDER BY gold DESC, silver DESC, bronze DESC
        """)
        
        stats_data = []
        for row in cursor.fetchall():
            stats_data.append({
                'country': row[0],
                'gold': row[1],
                'silver': row[2],
                'bronze': row[3],
                'total': row[4]
            })
    
    return jsonify({
        'total_medals': total_medals,
        'total_disqualifications': total_dq,
        'total_injuries': total_injuries,
        'by_country': stats_data
    })


if __name__ == '__main__':
    init_db()
    print("=" * 70)
    print("🌐 Веб-сервер Олимпийского сервиса запущен!")
    print("=" * 70)
    print("📱 Открой в браузере: http://127.0.0.1:5000")
    print("🛑 Для остановки нажми Ctrl+C")
    print("=" * 70)
    app.run(debug=True, host='127.0.0.1', port=5000)
