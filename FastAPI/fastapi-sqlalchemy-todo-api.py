from typing import Annotated
from fastapi import FastAPI, Depends, HTTPException, status, Response
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, String, Boolean, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, Session

# Database Setup (Video #16)
DATABASE_URL = "sqlite:///./todos.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# SQLAlchemy 2.0 Declarative Base (Video #16)
class Base(DeclarativeBase):
    pass

# Todo Model (Video #16)
class Todo(Base):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), index=True)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Schemas
class TodoCreate(BaseModel):
    title: str
    completed: bool = False

class TodoUpdate(BaseModel):
    # Optional fields for PATCH (partial updates)
    title: str | None = None
    completed: bool | None = None

class TodoResponse(BaseModel):
    id: int
    title: str
    completed: bool

    model_config = ConfigDict(from_attributes=True)

# FastAPI App & DB Dependency
app = FastAPI()

def get_db():
    with SessionLocal() as db:
        yield db

# Session is a way to talk to the database
DbSession = Annotated[Session, Depends(get_db)]

# --- CREATE ---
@app.post("/todos/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate, db: DbSession):
    db_todo = Todo(title=todo.title, completed=todo.completed)
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

# --- READ (All & Single by ID) ---
@app.get("/todos/", response_model=list[TodoResponse])
def read_todos(db: DbSession, skip: int = 0, limit: int = 100):
    stmt = select(Todo).offset(skip).limit(limit)
    return db.scalars(stmt).all()

@app.get("/todos/{todo_id}", response_model=TodoResponse)
def read_todo(todo_id: int, db: DbSession):
    db_todo = db.get(Todo, todo_id)
    if not db_todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    return db_todo

# --- UPDATE (PUT & PATCH) ---
@app.put("/todos/{todo_id}", response_model=TodoResponse)
def replace_todo(todo_id: int, todo: TodoCreate, db: DbSession):
    db_todo = db.get(Todo, todo_id)
    if not db_todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    
    db_todo.title = todo.title
    db_todo.completed = todo.completed
    db.commit()
    db.refresh(db_todo)
    return db_todo

@app.patch("/todos/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, todo_update: TodoUpdate, db: DbSession):
    db_todo = db.get(Todo, todo_id)
    if not db_todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
    
    update_data = todo_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_todo, key, value)
        
    db.commit()
    db.refresh(db_todo)
    return db_todo

# --- DELETE ---
@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, db: DbSession):
    db_todo = db.get(Todo, todo_id)
    if not db_todo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        
    db.delete(db_todo)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
