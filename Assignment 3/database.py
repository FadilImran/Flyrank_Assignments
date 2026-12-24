import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

def open_connection():
    connection = psycopg.connect(os.environ["DATABASE_URL"])
    cursor = connection.cursor()

    return connection, cursor

def initialize_database(connection, cursor):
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

    connection.commit()

def read_tasks(cursor):
    query = "SELECT id, title, done FROM tasks"
    cursor.execute(query)
    tasks = [
        {
            "id": task[0],
            "title": task[1],
            "done": bool(task[2])
        } for task in cursor.fetchall()
    ]

    return tasks

def read_task(cursor, id):
    query = "SELECT id, title, done FROM tasks WHERE id = %s"
    cursor.execute(query, (id,))
    task = cursor.fetchone()

    if task is None:
        return None

    return {
        "id": task[0],
        "title": task[1],
        "done": bool(task[2])
    }

def write_task(connection, cursor, task):
    query = "INSERT INTO tasks (title, done) VALUES (?,?)"
    cursor.execute(query, (task.title, task.done))
    connection.commit()

    id = cursor.lastrowid

    created_task = read_task(cursor=cursor, id=id)

    return created_task

def update_task(connection, cursor, id, changes):
    query = """
        UPDATE tasks
        SET title = COALESCE(?, title), done = COALESCE(?, done)
        WHERE id = ?
    """
    with connection:
        cursor.execute(query, (changes.get("title"), changes.get("done"), id))
        if cursor.rowcount == 0:
            return None

        return read_task(cursor=cursor, id=id)


def delete_task(connection, cursor, id):
    query = "DELETE FROM tasks WHERE id = ?"
    with connection:
        cursor.execute(query, (id,))
        return cursor.rowcount > 0

def close_connection(connection):
    connection.commit()
