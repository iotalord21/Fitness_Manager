import sqlite3

def init_db():
    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS workout_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exercise TEXT,
            reps INTEGER,
            date TEXT,
            duration REAL,
            calories REAL
        )
    ''')
    conn.commit()
    conn.close()

def log_workout(exercise, reps, date, duration, calories):
    conn = sqlite3.connect("fitness.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO workout_logs (exercise, reps, date, duration, calories) VALUES (?, ?, ?, ?, ?)",
                   (exercise, reps, date, duration, calories))
    conn.commit()
    conn.close()
