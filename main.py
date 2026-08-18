

from typing import List, Sequence
from fastapi import FastAPI, status, Depends, HTTPException
from .models import Task
from .database import Base, engine, get_db
from . import schema
from sqlalchemy.orm import Session
from sqlalchemy import select

Base.metadata.create_all(engine)
app = FastAPI()

@app.post(
        path='/tasks/',
        response_model=schema.TaskCreate,
        status_code=status.HTTP_201_CREATED,
)
def create_task(task: schema.TaskCreate, db: Session=Depends(get_db)) -> Task:
    db_task = Task(**task.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get(
    path='/tasks/',
    response_model=List[schema.TaskResponse],
)
def list_tasks(db: Session=Depends(get_db)) -> Sequence[Task]:
    stmt = select(Task)
    tasks = db.scalars(stmt).all()
    return tasks


def get_task_or_404(task_id: int, db: Session) -> Task:
    '''
    Helper method to fetch a task from the database using it's id.
    raises an HTTP 404 error if the object is not found.
    '''
    task = db.get(Task, task_id)
    if task:
        return task
    raise HTTPException(
        status.HTTP_404_NOT_FOUND,
        f'Task with id {task_id} not found.'
    )
    

@app.get(
    path='/tasks/{task_id}/',
    response_model=schema.TaskResponse,
)
def get_task(task_id: int, db: Session=Depends(get_db)):
    return get_task_or_404(task_id, db)

@app.patch(
    path='/tasks/{task_id}/',
    response_model=schema.TaskResponse,
)
def update_task(task_id: int, task_update: schema.TaskUpdate, db: Session=Depends(get_db)):
    db_task = get_task_or_404(task_id, db)
    update_data = task_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)

    db.commit()
    db.refresh(db_task)
    return db_task

@app.delete(
    path='/tasks/{task_id}/',
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_task(task_id: int, db: Session=Depends(get_db)):
    db_task = get_task_or_404(task_id, db)
    db.delete(db_task)
    db.commit()