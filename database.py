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
def add_subscriptions(user_id, city):
    db_path = os.path.join(os.path.dirname(__file__), 'bot_database.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('INSERT OR IGNORE INTO subscriptions (user_id, city) VALUES (?, ?)',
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

# ТЕСТ
if __name__ == '__main__':
    init_bd()
    test_user_id = 111222333
    add_user(test_user_id, '', 'test_user')
    add_subscriptions(test_user_id, 'Москва')
    add_subscriptions(test_user_id, 'Омск')
    subs = get_user_subscriptions(test_user_id)
    print(f"Подписки теста: {subs}")
