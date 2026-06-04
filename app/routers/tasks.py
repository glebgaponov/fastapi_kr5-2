from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from app.schemas import Task, TaskCreate, TaskStatusUpdate, User
from app.storage import TaskStorage
from app.dependencies import get_current_user, get_storage

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=Task, status_code=201)
def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task_id = storage.next_id()
    task = Task(
        id=task_id,
        title=task_data.title,
        description=task_data.description,
        status=task_data.status,
        priority=task_data.priority,
        owner_id=current_user.id,
    )
    storage.tasks[task_id] = task
    return task


@router.get("", response_model=list[Task])
def list_tasks(
    status: Optional[str] = None,
    min_priority: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    tasks = [t for t in storage.tasks.values() if t.owner_id == current_user.id]
    if status is not None:
        tasks = [t for t in tasks if t.status == status]
    if min_priority is not None:
        tasks = [t for t in tasks if t.priority >= min_priority]
    return tasks


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.tasks.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}/status", response_model=Task)
def update_task_status(
    task_id: int,
    status_update: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.tasks.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = task.model_copy(update={"status": status_update.status})
    storage.tasks[task_id] = updated
    return updated


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage),
):
    task = storage.tasks.get(task_id)
    if task is None or task.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Task not found")
    del storage.tasks[task_id]
