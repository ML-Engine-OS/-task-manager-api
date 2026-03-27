from sqlalchemy.orm import Session
from passlib.context import CryptContext
import models

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_user(db: Session, email: str, username: str, password: str):
    hashed = pwd_context.hash(password)
    user = models.User(email=email, username=username, hashed_password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email, "username": user.username}

def authenticate_user(db: Session, email: str, password: str):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user or not pwd_context.verify(password, user.hashed_password):
        return None
    return user

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_tasks(db: Session, owner_id: int):
    return db.query(models.Task).filter(models.Task.owner_id == owner_id).all()

def create_task(db: Session, title: str, description: str, owner_id: int, tags: str = "", recurrence: str = "none"):
    task = models.Task(title=title, description=description, owner_id=owner_id, tags=tags, recurrence=recurrence)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

def toggle_task(db: Session, task_id: int, owner_id: int):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == owner_id
    ).first()
    if not task:
        return None
    task.completed = not task.completed
    db.commit()
    db.refresh(task)
    return task

def delete_task(db: Session, task_id: int, owner_id: int):
    task = db.query(models.Task).filter(
        models.Task.id == task_id,
        models.Task.owner_id == owner_id
    ).first()
    if task:
        db.delete(task)
        db.commit()
    return {"deleted": task_id}