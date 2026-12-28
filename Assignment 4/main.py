import os
from fastapi import FastAPI, Request, Response, status, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictBool
from fastapi.middleware.cors import CORSMiddleware
from database import (
    open_connection, initialize_database, read_task, read_tasks,
    write_task, update_task as update_database_task, delete_task, close_connection
)

from dotenv import load_dotenv
from supabase import ClientOptions, create_client
from supabase_auth.errors import AuthApiError, AuthRetryableError, AuthWeakPasswordError

app = FastAPI()
load_dotenv()

supabase_url = os.environ["SUPABASE_URL"]
supabase_key = os.environ["SUPABASE_KEY"]

connection, cursor = open_connection()

bearer = HTTPBearer(auto_error=False, bearerFormat="JWT")

initialize_database(connection=connection, cursor=cursor)

def create_auth_client():
    # Each request gets its own session so users cannot share login state.
    return create_client(
        supabase_url,
        supabase_key,
        options=ClientOptions(auto_refresh_token=False, persist_session=False),
    )

def auth_unavailable():
    return JSONResponse(status_code=503, content={"error": "Authentication service unavailable"})

def require_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):
    if credentials is None or len(credentials.credentials.split()) != 1:
        raise AuthApiError("Access token required", 401, None)

    token = credentials.credentials
    client = create_auth_client()

    try:
        result = client.auth.get_user(token)
    except AuthApiError as exc:
        if exc.status in (400, 401, 403):
            raise AuthApiError("Invalid or expired token", 401, None) from exc
        raise

    return result.user, token, client

@app.exception_handler(AuthRetryableError)
async def auth_retry_error(request: Request, exc: AuthRetryableError):
    return auth_unavailable()

@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"error": exc.errors()[0]["msg"]},
    )

@app.exception_handler(AuthApiError)
async def auth_error(request: Request, exc: AuthApiError):
    if exc.code == "invalid_credentials":
        return JSONResponse(status_code=401, content={"error": "Invalid login credentials"})
    if exc.status == 401:
        return JSONResponse(status_code=401, content={"error": exc.message})
    if exc.status == 429:
        return JSONResponse(status_code=429, content={"error": "Too many requests"})
    if exc.status >= 500:
        return auth_unavailable()
    return JSONResponse(status_code=400, content={"error": exc.message})

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AuthInput(BaseModel):
    email: str = Field(min_length=1)
    password: str = Field(min_length=1)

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

@app.post("/auth/signup", status_code=201, description="Sign up user")
def sign_up(credentials: AuthInput):
    try:
        result = create_auth_client().auth.sign_up(credentials.model_dump())
    except AuthWeakPasswordError:
        return JSONResponse(status_code=400, content={"error": "Password is too weak"})

    return result.user

@app.post("/auth/login", description="Logs user in")
def log_in(credentials: AuthInput):
    result = create_auth_client().auth.sign_in_with_password(credentials.model_dump())
    if result.session is None:
        return auth_unavailable()

    return {
        "access_token": result.session.access_token,
        "refresh_token": result.session.refresh_token,
    }

@app.get("/public/info", description="returns welcome message")
def get_message(response: Response):
    response.status_code = status.HTTP_200_OK
    return {
        "message": "Welcome stranger! This info is public."
    }

@app.get("/protected/profile")
def get_profile(auth=Depends(require_user)):
    user, _, _ = auth
    return {
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at,
    }


@app.get("/protected/dashboard")
def get_dashboard(auth=Depends(require_user)):
    user, _, _ = auth
    return {"message": f"Welcome, {user.email}!"}


@app.post("/auth/logout", status_code=204)
def log_out(auth=Depends(require_user)):
    _, token, client = auth
    client.auth.admin.sign_out(token, scope="local")
    return Response(status_code=204)
    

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
