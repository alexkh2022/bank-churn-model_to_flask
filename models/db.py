"""
init_db()
    Якщо відсутній ./db/app.db, то створити його при першому запуску програми.
    Якщо в app.db відсутні таблиці users та scores, то створити їх при першому запуску програми.    
"""

import os
import sqlite3
import sys

DB_DIR = "db"
DB_FILE = "app.db"
DB_PATH = os.path.join(DB_DIR, DB_FILE)


def get_db():
    try:
        conn = sqlite3.connect(f"file:{DB_PATH}?mode=rw", uri=True)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.OperationalError:
        raise RuntimeError(
            f"Database not found / База даних не знайдена: {DB_PATH}. run init_db() first / Запусти init_db() спочатку.")


def init_db():
    """Initialize the database connection."""

    # sys.exit(1) - OSError, creating directory 'db' error
    # sys.exit(2) - any other error, creating directory 'db' error
    # sys.exit(3) - SQLite error, creating database 'db.db' error

    # path = os.path.join('..', 'db') # for testing in jupyter notebook,
    # IMPORTANT: CWD (current working directory) for app.py is project root, for init_db is ./models !!
    # path = os.path.join('db')
    # не запускати з директорії models `cd models && python db.py` - БД з'явиться в models/db/app.db
    # тількт  python ./models/db.py - щоб CWD був коренем проекту і БД створилась в ./db/app.db
    try:
        os.makedirs(DB_DIR, exist_ok=True)
        print(f"Directory {DB_DIR} is ready.")
    except OSError as e:
        print(f"Error creating directory: {e}")
        sys.exit(1)
    except Exception as e:
        # ловить інші помилки але після OSError не повинно спрацювати
        print(f"Error creating directory: {e}")
        sys.exit(2)

    # Перевірити наявність в ./db файлу бази даних, якщо його немає - створити його
    # path_to_db = os.path.join(path, 'app.db')
    try:
        with sqlite3.connect(DB_PATH) as conn:
            print(f"Database '{DB_PATH}' is ready.")
            cur = conn.cursor()
            # IF NOT EXISTS - заглушка, щоб не було помилки при повторному запуску скрипта
            query_1 = """
            CREATE TABLE IF NOT EXISTS users (
                id            INTEGER   PRIMARY KEY AUTOINCREMENT,
                login         TEXT      NOT NULL UNIQUE,
                password_hash TEXT      NOT NULL,
                role          TEXT      NOT NULL CHECK(role IN ('first_admin', 'admin', 'manager')),
                created_by    INTEGER   REFERENCES users(id),
                is_active     INTEGER   NOT NULL DEFAULT 1,
                created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
            query_2 = """
            CREATE TABLE IF NOT EXISTS scores (
                id                 INTEGER   PRIMARY KEY AUTOINCREMENT,
                manager_id         INTEGER   NOT NULL REFERENCES users(id),
                created_at         TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                credit_score       INTEGER,
                age                INTEGER,
                tenure             INTEGER,
                balance            REAL,
                num_of_products    INTEGER,
                has_cr_card        INTEGER,
                is_active_member   INTEGER,
                estimated_salary   REAL,
                gender             TEXT,
                prob_rf            REAL,
                prob_xgb           REAL,
                prob_avg           REAL,
                risk_level         TEXT,
                mrb                REAL,
                nim_at_scoring     REAL,
                recommended_action TEXT,
                client_segment     INTEGER
            );
            """
            cur.execute(query_1)
            cur.execute(query_2)
            conn.commit()
            print(f"tables users, scores is ready.")
    except sqlite3.Error as e:
        print(f"SQLite error: {e}")
        sys.exit(3)
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    print("Running db.py directly - dev/test mode.")

    # дозволяє запускати db.py з будь-якої директорії, але БД буде створюватись в корені проекту, а не там де запущений db.py
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(ROOT)
    # print(f"file : {(os.path.abspath(__file__))}")
    # print(f"parent dir / file : {os.path.dirname(os.path.abspath(__file__))}")
    # print(f"Current ROOT: {ROOT}")
    # print(f"Current working directory: {os.getcwd()}")

    init_db()
    conn = get_db()
    # print("OK:", conn.execute(
    #     "SELECT name FROM sqlite_master WHERE type='table'").fetchall())

    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    # row["name"] бо row_factory = sqlite3.Row
    print("Tables:", [row["name"] for row in tables])
    conn.close()
