from fastapi import APIRouter, Depends, HTTPException
from app.schemas import User, AdminStats
from app.storage import TaskStorage
from app.dependencies import require_admin, get_storage

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def get_stats(
    admin: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
):
    tasks = list(storage.tasks.values())
    by_status: dict[str, int] = {"todo": 0, "in_progress": 0, "done": 0}
    for task in tasks:
        by_status[task.status] = by_status.get(task.status, 0) + 1
    return AdminStats(total_tasks=len(tasks), by_status=by_status)


@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(
    task_id: int,
    admin: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage),
):
    if task_id not in storage.tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del storage.tasks[task_id]
