from fastapi import FastAPI, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()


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

class Task:
    def __init__(self, id, title, done):
        self.id = id
        self.title = title
        self.done = done
    
    def __repr__(self):
        return f"Task Id: {self.id} ---- Title:{self.title} ---- Done ?: {self.done}"
    
    def setTitle(self, title: str):
        self.title = title
    
    def setDone(self, done: bool):
        self.done = done

class Input(BaseModel):
    title: str
    done: bool = False

objects = [
    Task(1, "Start Assignment", True),
    Task(2, "Finish Learning FastAPI", False),
    Task(3, "Finish Assignment", False)
]
next_id = max(task.id for task in objects) + 1

@app.get("/")
async def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"]
    }

@app.get("/health")
async def health():
    return {"status":"ok"}

@app.get("/tasks")
async def get_tasks():
    return objects

@app.get("/tasks/{id}")
async def get_task(id: int, response: Response):
    for task in objects:
        if task.id == id:
            response.status_code = status.HTTP_200_OK
            return task
    
    response.status_code = status.HTTP_404_NOT_FOUND
    return {"error": f"Task {id} not found"}

@app.post("/tasks")
async def add_task(task: Input, response: Response):
    global next_id
    if not task or not task.title:
        response.status_code = status.HTTP_400_BAD_REQUEST
        return {"error": "Title is missing or empty"}

    task_entry = Task(
        next_id,
        task.title,
        False
    )

    objects.append(task_entry)
    next_id += 1
    response.status_code = status.HTTP_201_CREATED
    return task_entry

@app.delete("/tasks/{id}")
async def remove_task(id: int, response: Response):
    for task in objects:
        if task.id == id:
            objects.remove(task)
            response.status_code = status.HTTP_204_NO_CONTENT
            return
    
    response.status_code = status.HTTP_404_NOT_FOUND
    return {"error": "Unknown ID"}

@app.put("/tasks/{id}")
async def update_task(id: int, task_entry: Input, response: Response):
    if not task_entry or not task_entry.title or not isinstance(task_entry.done, bool):
        response.status_code = status.HTTP_400_BAD_REQUEST
        return {"error": "Missing Title or invalid status"}
    
    for task in objects:
        if task.id == id:
            task.setTitle(task_entry.title)
            task.setDone(task_entry.done)
            response.status_code = status.HTTP_200_OK
            return task
        
    response.status_code = status.HTTP_404_NOT_FOUND
    return {"error": "Unknown ID"}
