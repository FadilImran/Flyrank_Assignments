import sqlite3

def open_connection():
    connection = sqlite3.connect("tasks.db")
    cursor = connection.cursor()

    return connection, cursor

def initialize_database(connection, cursor):
    create_table_query = """
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        done INTEGER DEFAULT 0
    )
    """
    cursor.execute(create_table_query)

    example_tasks = [
        ("Start Assignment", True),
        ("Finish Learning FastAPI", False),
        ("Finish Assignment", False)
    ]

    insert_examples_query = "INSERT INTO tasks (title, done) VALUES (?, ?)"
    get_all_records_query = "SELECT EXISTS(SELECT 1 FROM tasks)"

    cursor.execute(get_all_records_query)
    has_tasks = cursor.fetchone()[0]

    if not has_tasks:
        cursor.executemany(insert_examples_query, example_tasks)

def close_connection(connection):
    connection.commit()