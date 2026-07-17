from itertools import count
from typing import Optional


class InMemoryTaskRepository:
    def __init__(self):
        self._tasks = [
            {"id": 1, "title": "Buy milk", "done": False},
            {"id": 2, "title": "Write README", "done": False},
            {"id": 3, "title": "Learn FastAPI", "done": True},
        ]
        self._id_counter = count(4)

    async def list_all(self) -> list[dict]:
        return self._tasks

    async def get(self, task_id: int) -> Optional[dict]:
        for task in self._tasks:
            if task["id"] == task_id:
                return task
        return None

    async def create(self, title: str) -> dict:
        task = {"id": next(self._id_counter), "title": title, "done": False}
        self._tasks.append(task)
        return task

    async def update(
        self, task_id: int, title: Optional[str], done: Optional[bool]
    ) -> Optional[dict]:
        task = await self.get(task_id)
        if task is None:
            return None
        if title is not None:
            task["title"] = title
        if done is not None:
            task["done"] = done
        return task

    async def delete(self, task_id: int) -> bool:
        task = await self.get(task_id)
        if task is None:
            return False
        self._tasks.remove(task)
        return True
