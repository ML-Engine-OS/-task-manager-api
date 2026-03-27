from fastapi import FastAPI, Depends, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import engine, get_db
import models, crud, auth

models.Base.metadata.create_all(bind=engine)
app = FastAPI(title="Task Manager API")

app.add_middleware(CORSMiddleware, allow_origins=["*"],
    allow_methods=["*"], allow_headers=["*"])

class AuthRequest(BaseModel):
    email: str
    username: str = None
    password: str

@app.get("/", response_class=HTMLResponse)
def read_root():
    with open("frontend.html", "r", encoding="utf-8") as f:
        return f.read()

# Auth
@app.post("/register")
def register(req: AuthRequest, db: Session = Depends(get_db)):
    try:
        return crud.create_user(db, req.email, req.username, req.password)
    except Exception as e:
        raise HTTPException(status_code=400, detail="Email ou username déjà utilisé")

@app.post("/token")
def login(req: AuthRequest, db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, req.email, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect.")
    return {"access_token": auth.create_token(user.email), "token_type": "bearer", "username": user.username, "email": user.email}

class TaskRequest(BaseModel):
    title: str
    description: str = ""
    tags: str = ""
    recurrence: str = "none"  # none, daily, weekly, monthly

# Tasks
@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db),
              current_user=Depends(auth.get_current_user)):
    return crud.get_tasks(db, current_user.id)

@app.post("/tasks")
def create_task(req: TaskRequest, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    return crud.create_task(db, req.title, req.description, current_user.id, req.tags, req.recurrence)

@app.put("/tasks/{task_id}")
def toggle_task(task_id: int, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    return crud.toggle_task(db, task_id, current_user.id)

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    return crud.delete_task(db, task_id, current_user.id)

# Archive task
@app.put("/tasks/{task_id}/archive")
def archive_task(task_id: int, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.archived = not task.archived
    db.commit()
    db.refresh(task)
    return task

# Search tasks
@app.get("/tasks/search/{query}")
def search_tasks(query: str, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    tasks = db.query(models.Task).filter(
        models.Task.owner_id == current_user.id,
        models.Task.archived == False,
        (models.Task.title.ilike(f"%{query}%")) | (models.Task.tags.ilike(f"%{query}%"))
    ).all()
    return tasks

# Time tracking - start task
@app.put("/tasks/{task_id}/start")
def start_task(task_id: int, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    from datetime import datetime
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    task.start_time = datetime.utcnow()
    db.commit()
    db.refresh(task)
    return task

# Time tracking - stop task
@app.put("/tasks/{task_id}/stop")
def stop_task(task_id: int, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    from datetime import datetime
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == current_user.id
    ).first()
    if not task or not task.start_time:
        raise HTTPException(status_code=404, detail="Task not found or not started")
    duration = (datetime.utcnow() - task.start_time).total_seconds() / 60
    task.duration_minutes += duration
    task.start_time = None
    db.commit()
    db.refresh(task)
    return task

# User theme preference
@app.put("/user/theme/{theme}")
def set_theme(theme: str, db: Session = Depends(get_db),
              current_user=Depends(auth.get_current_user)):
    if theme not in ["dark", "light"]:
        raise HTTPException(status_code=400, detail="Invalid theme")
    current_user.theme = theme
    db.commit()
    db.refresh(current_user)
    return {"theme": current_user.theme}

# Get statistics
@app.get("/stats")
def get_stats(db: Session = Depends(get_db),
              current_user=Depends(auth.get_current_user)):
    tasks = db.query(models.Task).filter(
        models.Task.owner_id == current_user.id,
        models.Task.archived == False
    ).all()
    total = len(tasks)
    completed = len([t for t in tasks if t.completed])
    total_time = sum([t.duration_minutes for t in tasks])
    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "pending_tasks": total - completed,
        "completion_rate": round((completed / total * 100) if total > 0 else 0, 1),
        "total_time_minutes": round(total_time, 1)
    }

# WebSocket (bonus temps réel)
connected_clients = []

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            for client in connected_clients:
                await client.send_text(f"Update: {data}")
    except:
        connected_clients.remove(websocket)