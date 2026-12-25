import os
from fastapi import FastAPI, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictBool
from fastapi.middleware.cors import CORSMiddleware
from database import (
    open_connection, initialize_database, read_task, read_tasks,
    write_task, update_task as update_database_task, delete_task, close_connection
)

from dotenv import load_dotenv
from supabase import create_client

app = FastAPI()
load_dotenv()

supabase = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"],
)

connection, cursor = open_connection()
initialize_database(connection=connection, cursor=cursor)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": exc.errors()[0]["msg"]},
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Input(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, strict=True)
    done: StrictBool = False

class UpdateInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: str | None = Field(default=None, min_length=1, strict=True)
    done: StrictBool | None = None


@app.get("/", description="Returns the API name, version, and endpoints.")
async def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

@app.get("/health", description="Checks whether the server is running.")
async def health():
    return {"status":"ok"}

@app.get("/tasks", description="Lists all tasks.")
async def get_tasks():
    return read_tasks(cursor=cursor)

@app.get("/tasks/{id}", description="Finds a task by ID.")
async def get_task(id: int, response: Response):
    task = read_task(cursor=cursor, id=id)
    if task is not None:
        response.status_code = status.HTTP_200_OK
        return task
    
    response.status_code = status.HTTP_404_NOT_FOUND
    return {"error": "Task not found"}

@app.post("/tasks", status_code=201, description="Creates a new task.")
async def add_task(task: Input, response: Response):
    task_entry = write_task(connection=connection, cursor=cursor, task=task)
    response.status_code = status.HTTP_201_CREATED
    return task_entry

@app.delete("/tasks/{id}", status_code=204, response_class=Response, description="Deletes a task by ID.")
async def remove_task(id: int, response: Response):
    deleted = delete_task(connection=connection, cursor=cursor, id=id)
    if deleted:
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return JSONResponse(status_code=404, content={"error": f"Task {id} not found"})

@app.put("/tasks/{id}", description="Updates a task title, completion status, or both.")
async def update_task(id: int, task_entry: UpdateInput, response: Response):
    changes = task_entry.model_dump(exclude_unset=True)
    if not changes or any(value is None for value in changes.values()):
        response.status_code = status.HTTP_400_BAD_REQUEST
        return {"error": "Provide a valid title, done status, or both"}
    
    task = update_database_task(connection=connection, cursor=cursor, id=id, changes=changes)
    if task is not None:
        response.status_code = status.HTTP_200_OK
        return task

    response.status_code = status.HTTP_404_NOT_FOUND
    return {"error": f"Task {id} not found"}

close_connection(connection=connection)