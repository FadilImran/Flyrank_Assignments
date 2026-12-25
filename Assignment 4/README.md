# Assignment 3 — Task API with FastAPI and PostgreSQL

Create tasks, edit their titles, mark them complete, and delete them through a JSON API. Docker Compose starts FastAPI and PostgreSQL 17 together. The API waits for PostgreSQL to accept connections, creates the tasks table, and adds three examples if the table is empty.

## Run in PowerShell

Start Docker Desktop with Linux containers enabled. Make sure port 3000 is free. From a fresh terminal, run the following commands once:

```powershell
git clone https://github.com/FadilImran/Flyrank_Assignments.git
cd "Flyrank_Assignments/Assignment 3"
Copy-Item .env.example .env
```

In `.env`, replace `your_password` with a local development password. Use letters and digits so it works directly in the connection URL. Keep this file private.

| Variable | Where it applies |
| --- | --- |
| `POSTGRES_PASSWORD` | Compose uses this to initialize the database and build the API connection URL. Set it before the first start. |
| `DATABASE_URL` | For Python running outside Docker, use the URL in `.env.example` with your local database password. Compose supplies its own URL targeting `db:5432`. |

From the Assignment 3 folder, start the stack with:

```powershell
docker compose up
```

Once Uvicorn starts, open [Swagger UI](http://localhost:3000/docs) or run the following check in another terminal.

## Example response on a fresh database

```powershell
curl.exe -i http://localhost:3000/tasks
```

```http
HTTP/1.1 200 OK
date: Thu, 24 Dec 2026 17:40:48 GMT
server: uvicorn
content-length: 155
content-type: application/json
vary: Origin

[{"id":1,"title":"Start Assignment","done":true},{"id":2,"title":"Finish Learning FastAPI","done":false},{"id":3,"title":"Finish Assignment","done":false}]
```

## Endpoints

| Method | Path | Request and result |
| --- | --- | --- |
| GET | `/` | 200 — API name, version, and endpoints |
| GET | `/health` | 200 — API status |
| GET | `/tasks` | 200 — all tasks |
| GET | `/tasks/{id}` | 200 — one task, or 404 if missing |
| POST | `/tasks` | 201 — creates a task from `{"title":"Read the docs"}`. Optional `done` defaults to false. |
| PUT | `/tasks/{id}` | 200 — updates the title, completion status, or both. Send `{"done":true}` to mark a task complete. Returns 404 if missing. |
| DELETE | `/tasks/{id}` | 204 — empty response, or 404 if missing |

Invalid input returns 400. Titles must contain at least one non-whitespace character.

## Verify persistence

Create a task in Swagger UI and note its ID. From the Assignment 3 folder, run:

```powershell
docker compose down
docker compose up -d --wait
curl.exe -i http://localhost:3000/tasks
```

Look for the same ID and title. The named volume `taskdata` keeps database files when containers are removed. Adding `-v` to `docker compose down` deletes that volume and its tasks.

## Inspect PostgreSQL

```powershell
docker compose exec db psql -U postgres -d tasks -c "\dt"
docker compose exec db psql -U postgres -d tasks -c "SELECT * FROM tasks ORDER BY id;"
```

The screenshot shows the three seed tasks and a fourth task created during the restart test. PostgreSQL displays true as `t` and false as `f`.

![PostgreSQL tasks table with three seed rows and the Stage 4 restart test](PostgreSQL-screenshot.png)
