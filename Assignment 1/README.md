# Assignment 1 - Task API

A simple FastAPI CRUD API that stores tasks in memory. Restarting the server restores the three example tasks.

## Run locally

Requires Python 3.10 or newer. From the `Assignment 1` folder, install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the server:

```bash
python -m uvicorn main:app --reload
```

Open [Swagger UI](http://localhost:8000/docs) to try the endpoints.

## Endpoints

| Method | Path | Description | Success |
|---|---|---|---|
| GET | `/` | API information | 200 |
| GET | `/health` | Health check | 200 |
| GET | `/tasks` | List tasks | 200 |
| GET | `/tasks/{id}` | Get a task | 200 |
| POST | `/tasks` | Create a task with a title | 201 |
| PUT | `/tasks/{id}` | Update title or done status | 200 |
| DELETE | `/tasks/{id}` | Delete a task | 204 |

Invalid requests return 400 and unknown task IDs return 404, with a JSON error message.

## Example curl request

```bash
curl -i http://localhost:8000/
```

```http
HTTP/1.1 200 OK
date: Sun, 20 Dec 2026 13:15:32 GMT
server: uvicorn
content-length: 58
content-type: application/json

{"name":"Task API","version":"1.0","endpoints":["/tasks"]}
```
