from fastapi import APIRouter, HTTPException
from ...schemas import TASKS

router = APIRouter(prefix="/api", tags=["tasks"])


@router.get("/task/{task_id}")
async def get_task(task_id: str):
    """
    Возвращает задачу с видимыми тестами.
    """
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task
