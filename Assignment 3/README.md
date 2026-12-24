# Assignment 3 - Containerize your stack

This assignment moves the FastAPI task API from SQLite to PostgreSQL. Stage 0 runs the database in Docker.

## Stage 0 - Start PostgreSQL

Start Docker Desktop and run this command once in PowerShell. Replace the password placeholder with a local development password.

```powershell
docker run --name taskdb -e POSTGRES_PASSWORD="<local-password>" -e POSTGRES_DB=tasks -p 5432:5432 -v taskdata:/var/lib/postgresql/data -d postgres:17
```

PostgreSQL listens on localhost port 5432. The named volume `taskdata` stores the database files. To restart the existing container after stopping it, run `docker start taskdb`.

## Verify the database

```powershell
docker ps
docker exec -it taskdb psql -U postgres -d tasks
```

Check that `taskdb` shows a status of `Up`. At the `tasks=#` prompt, run `\dt` to list tables. During Stage 0, PostgreSQL returned `Did not find any relations.` because the database was empty. Enter `\q` to exit.
