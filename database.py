import sqlite3
import os

# Функция для создания БД
def init_bd():
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS weather_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INT NOT NULL,
        city TEXT NOT NULL,
        temperature REAL NOT NULL,
        request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
    conn.commit()
    conn.close()

# Функция для сохранения в истории в базу данных
def save_weather(user_id, city, temp):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO weather_history (user_id, city, temperature)
    VALUES (?, ?, ?)
    """, (user_id, city, temp))
    conn.commit()
    conn.close()

# Функция для получения истории пользователя из БД
def get_user_history(user_id):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT city, temperature, request_date
    FROM weather_history
    WHERE user_id = ?
    ORDER BY id DESC
    LIMIT 5
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows

# Функция получения количества запросов из БД
def get_user_stats(user_id):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM weather_history WHERE user_id = ?', (user_id,))
    count = cursor.fetchone()[0]
    conn.close()
    return count

