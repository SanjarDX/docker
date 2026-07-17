from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import Response

from models import TaskIn, TaskUpdate
from repository import TaskRepository

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_repo(request: Request) -> TaskRepository:
    return request.app.state.repo


@router.get("", description="List all tasks.")
async def list_tasks(repo: TaskRepository = Depends(get_repo)):
    return await repo.list_all()


@router.get("/{task_id}", description="Get one task by id. 404 if it doesn't exist.")
async def get_task(task_id: int, repo: TaskRepository = Depends(get_repo)):
    task = await repo.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    description="Create a task. Requires a non-empty title; done defaults to false.",
)
async def create_task(body: TaskIn, repo: TaskRepository = Depends(get_repo)):
    if not body.title.strip():
        raise HTTPException(status_code=400, detail="title is required")
    return await repo.create(body.title)


@router.put(
    "/{task_id}",
    description="Update a task's title and/or done status. 404 if unknown id.",
)
async def update_task(
    task_id: int, body: TaskUpdate, repo: TaskRepository = Depends(get_repo)
):
    if body.title is not None and not body.title.strip():
        raise HTTPException(status_code=400, detail="title cannot be empty")
    task = await repo.update(task_id, body.title, body.done)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    description="Delete a task. 404 if unknown id.",
)
async def delete_task(task_id: int, repo: TaskRepository = Depends(get_repo)):
    deleted = await repo.delete(task_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
