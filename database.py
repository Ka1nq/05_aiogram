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
        apparent_temp REAl,
        request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT NOT NULL
)
""")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subscriptions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    city TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    UNIQUE(user_id, city)
)
""")
    conn.commit()
    conn.close()

# Функция для сохранения в истории в базу данных
def save_weather(user_id, city, temp, feels_like):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO weather_history (user_id, city, temperature, apparent_temp)
    VALUES (?, ?, ?, ?)
    """, (user_id, city, temp, feels_like))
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

# Добавление пользователя
def add_user(user_id, username, first_name):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO users (user_id, username, first_name) VALUES (?, ? , ?)',
                   (user_id, username, first_name))
    conn.commit()
    conn.close()

# Добавление подписки
def add_subscription(user_id, city):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO subscriptions (user_id, city) VALUES (?, ?)',
                   (user_id, city))
    conn.commit()
    conn.close()

# Удаление подписки
def remove_subscription(user_id, city):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM subscriptions WHERE user_id = ? AND city = ?',
                   (user_id, city))
    conn.commit()
    conn.close()

# Получение подписок пользователя
def get_user_subscriptions(user_id):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT city FROM subscriptions WHERE user_id = ?',
                   (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [row[0] for row in rows]

# Получение всех подписок из базы
def get_all_subscriptions():
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT user_id, city FROM subscriptions')
    rows = cursor.fetchall()
    conn.close()
    return rows

# Получение последней температуры
def get_last_weather(user_id, city):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT temperature, apparent_temp
    FROM weather_history
    WHERE user_id = ? AND city = ?
    ORDER BY id DESC
    LIMIT 1
""", (user_id, city) 
)
    rows = cursor.fetchall()
    conn.close()
    return rows[0] if rows else (None, None)