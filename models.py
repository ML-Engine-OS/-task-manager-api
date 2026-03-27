#models ORM
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Float
from database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    theme = Column(String, default="dark")

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String, default="")
    completed = Column(Boolean, default=False)
    owner_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    archived = Column(Boolean, default=False)
    tags = Column(String, default="")  # comma-separated
    recurrence = Column(String, default="none")  # none, daily, weekly, monthly
    duration_minutes = Column(Float, default=0)  # time tracking
    start_time = Column(DateTime, nullable=True)  # when user started working