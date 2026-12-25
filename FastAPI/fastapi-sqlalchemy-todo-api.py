from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, String, Boolean, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

# 1. Database Setup
DATABASE_URL = "sqlite:///./todos.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 2. SQLAlchemy 2.0 Declarative Base
class Base(DeclarativeBase):
    pass

# 3. Fixed Todo Model
class Todo(Base):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)

# Create tables
Base.metadata.create_all(bind=engine)

# 4. Pydantic Schemas
class TodoCreate(BaseModel):
    title: str
    completed: bool = False

class TodoResponse(BaseModel):
    id: int
    title: str
    completed: bool

    model_config = ConfigDict(from_attributes=True)

# 5. FastAPI App & Routes
app = FastAPI()

def get_db():
    with SessionLocal() as db:
        yield db

DbSession = Annotated[Session, Depends(get_db)]

@app.post("/todos/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate, db: DbSession):
    db_todo = Todo(title=todo.title, completed=todo.completed)
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

@app.get("/todos/", response_model=list[TodoResponse])
def read_todos(db: DbSession, skip: int = 0, limit: int = 100):
    stmt = select(Todo).offset(skip).limit(limit)
    return db.scalars(stmt).all()
