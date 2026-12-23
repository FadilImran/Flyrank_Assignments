# Assignment 2 - Task API with SQLite

This assignment extends the FastAPI CRUD API from Assignment 1 by migrating task storage to SQLite. SQLite is a lightweight, file-based database supported directly by Python's `sqlite3` module and requires no separate database server.

## Progress

- [x] Stage 0 - Create the SQLite database and seed example tasks
- [x] Stage 1 - Read tasks from the database
- [x] Stage 2 - Insert new tasks into the database
- [x] Stage 3 - Update and delete tasks with SQL
- [x] Stage 4 - Explore SQLite queries
- [x] Stage 5 - Complete database documentation

Application startup creates `tasks.db` in the working directory, creates the `tasks` table if needed, and inserts three example tasks if the table is empty. The GET endpoints now read from SQLite and return task objects with boolean completion values. Unknown task IDs return HTTP 404. POST /tasks inserts a row into SQLite, commits the transaction, and returns the created task with its generated ID. Invalid requests return HTTP 400. Created tasks persist across application restarts. PUT /tasks/{id} updates one or both task fields using SQL, preserving omitted fields. DELETE /tasks/{id} removes the row and returns HTTP 204. All CRUD operations now use SQLite, and updates and deletions persist across restarts.

## Run locally

From the `Assignment 2` directory, using Python 3.10 or newer:

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open [Swagger UI](http://localhost:8000/docs) to explore the API.

## Database schema

| Column | SQLite type | Description |
| --- | --- | --- |
| `id` | INTEGER | Auto-incrementing primary key |
| `title` | TEXT | Required task title |
| `done` | INTEGER | Completion status (0 or 1), defaults to 0 |

## Verify database initialization

With Python 3.12 or newer, open the database from the project directory:

```bash
python -m sqlite3 tasks.db
```

Run the following query to see the seeded tasks:

```sql
SELECT * FROM tasks;
```

Restart the application and run the query again. The three example tasks should appear only once.

## SQL exploration

The following SQLite queries were exercised against the tasks database, including update and delete on a temporary copy of the five task records:

```sql
SELECT * FROM tasks;
SELECT * FROM tasks WHERE done = 1;
SELECT COUNT(*) FROM tasks;
UPDATE tasks SET done = 1;
DELETE FROM tasks WHERE done = 1;
```

The API returned five completed tasks after the manual update and an empty list after the manual delete. The original database was preserved.

## Database viewer

The SQLite viewer shows the `tasks` table after creating two additional tasks through the API.

![SQLite database viewer showing five tasks](database-viewer.png)

The following terminal session shows the result of running `SELECT * FROM tasks;`.

![SQLite query showing five task records](sql-query.png)

## API endpoints

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/tasks` | List tasks |
| GET | `/tasks/{id}` | Retrieve a task |
| POST | `/tasks` | Create a task |
| PUT | `/tasks/{id}` | Update a task |
| DELETE | `/tasks/{id}` | Delete a task |
