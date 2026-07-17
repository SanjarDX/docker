from typing import Optional

import asyncpg


class PostgresTaskRepository:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool

    async def list_all(self) -> list[dict]:
        rows = await self._pool.fetch("SELECT id, title, done FROM tasks ORDER BY id")
        return [dict(row) for row in rows]

    async def get(self, task_id: int) -> Optional[dict]:
        row = await self._pool.fetchrow(
            "SELECT id, title, done FROM tasks WHERE id = $1", task_id
        )
        return dict(row) if row else None

    async def create(self, title: str) -> dict:
        row = await self._pool.fetchrow(
            "INSERT INTO tasks (title, done) VALUES ($1, false) RETURNING id, title, done",
            title,
        )
        return dict(row)

    async def update(
        self, task_id: int, title: Optional[str], done: Optional[bool]
    ) -> Optional[dict]:
        row = await self._pool.fetchrow(
            """
            UPDATE tasks
            SET title = COALESCE($2, title),
                done = COALESCE($3, done)
            WHERE id = $1
            RETURNING id, title, done
            """,
            task_id,
            title,
            done,
        )
        return dict(row) if row else None

    async def delete(self, task_id: int) -> bool:
        result = await self._pool.execute("DELETE FROM tasks WHERE id = $1", task_id)
        return result.endswith(" 1")
