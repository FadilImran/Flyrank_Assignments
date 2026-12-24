import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

def open_connection():
    connection = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True)
    cursor = connection.cursor()

    return connection, cursor

def initialize_database(connection, cursor):
    with connection.transaction():
        _create_and_seed_tasks(cursor)


def _create_and_seed_tasks(cursor):
    create_table_query = """
    CREATE TABLE IF NOT EXISTS tasks (
        id SERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        done BOOLEAN DEFAULT FALSE
    )
    """
    cursor.execute(create_table_query)

    example_tasks = [
        ("Start Assignment", True),
        ("Finish Learning FastAPI", False),
        ("Finish Assignment", False)
    ]

    insert_examples_query = "INSERT INTO tasks (title, done) VALUES (%s, %s)"
    get_all_records_query = "SELECT EXISTS(SELECT 1 FROM tasks)"

    cursor.execute(get_all_records_query)
    has_tasks = cursor.fetchone()[0]

    if not has_tasks:
        cursor.executemany(insert_examples_query, example_tasks)


def read_tasks(cursor):
    query = "SELECT id, title, done FROM tasks"
    cursor.execute(query)
    return [_task_from_row(row) for row in cursor.fetchall()]

def read_task(cursor, id):
    query = "SELECT id, title, done FROM tasks WHERE id = %s"
    cursor.execute(query, (id,))
    return _task_from_row(cursor.fetchone())


def _task_from_row(task):
    if task is None:
        return None

    return {
        "id": task[0],
        "title": task[1],
        "done": bool(task[2])
    }

def write_task(connection, cursor, task):
    query = """
        INSERT INTO tasks (title, done) VALUES (%s, %s)
        RETURNING id, title, done
    """
    cursor.execute(query, (task.title, task.done))
    return _task_from_row(cursor.fetchone())

def update_task(connection, cursor, id, changes):
    query = """
        UPDATE tasks
        SET title = COALESCE(%s, title), done = COALESCE(%s, done)
        WHERE id = %s
        RETURNING id, title, done
    """
    cursor.execute(query, (changes.get("title"), changes.get("done"), id))
    return _task_from_row(cursor.fetchone())


def delete_task(connection, cursor, id):
    query = "DELETE FROM tasks WHERE id = %s"
    cursor.execute(query, (id,))
    return cursor.rowcount > 0

def close_connection(connection):
    connection.commit()
