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

# Tasks
@app.get("/tasks")
def get_tasks(db: Session = Depends(get_db),
              current_user=Depends(auth.get_current_user)):
    return crud.get_tasks(db, current_user.id)

@app.post("/tasks")
def create_task(req: TaskRequest, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    return crud.create_task(db, req.title, req.description, current_user.id)

@app.put("/tasks/{task_id}")
def toggle_task(task_id: int, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    return crud.toggle_task(db, task_id, current_user.id)

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db),
                current_user=Depends(auth.get_current_user)):
    return crud.delete_task(db, task_id, current_user.id)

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