# src/main.py
from fastapi import FastAPI
from src.presentation.api import tasks, auth, categories

app = FastAPI(
    title="ToDo List API",
    description="API для управления задачами",
    version="1.0.0"
)

app.include_router(tasks.router)
app.include_router(categories.router)
app.include_router(auth.router)

@app.get("/")
async def root():
    return {"message": "Welcome to ToDo List API"}