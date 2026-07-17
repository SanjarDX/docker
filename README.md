# Task API

CRUD API for a to-do list. Started as W2·A1 (in-memory only). W3·A2 swapped the storage for a real Postgres database running in Docker, without touching the routes or the request/response contract — that's the point of the repository layer.

## Run it (Docker — recommended)

```bash
cp .env.example .env
docker compose up --build
```

Server: `http://localhost:8000` · Swagger UI: `http://localhost:8000/docs` · Postgres: `localhost:5432`

`docker compose up` starts both the `app` and `db` containers. Postgres data lives in the named volume `pgdata`, so it survives container restarts and `docker compose down` (without `-v`).

## Run it (without Docker, against a local Postgres)

```bash
python -m venv venv
venv/Scripts/pip install -r requirements.txt
cp .env.example .env   # point DATABASE_URL at your own Postgres
venv/Scripts/python -m uvicorn main:app --port 8000
```

## Architecture: swappable storage

Routes (`routers/tasks.py`) depend on the `TaskRepository` interface (`repository.py`), not on a concrete storage backend. Two implementations exist:

- `in_memory_repository.py` — the original A1 store (a Python list), unused by the running app now but kept to prove the interface works both ways.
- `postgres_repository.py` — talks to Postgres via `asyncpg`. Wired into `app.state.repo` in `main.py`'s lifespan.

Swapping storage was changing **one file** (`main.py`'s lifespan, which repository it instantiates) — `routers/tasks.py`, `models.py`, and every endpoint's behavior/status codes are untouched.

## Endpoints

| Method | Path | Description | Success | Errors |
|---|---|---|---|---|
| GET | `/` | API info | 200 | — |
| GET | `/health` | Liveness check | 200 | — |
| GET | `/tasks` | List all tasks | 200 | — |
| GET | `/tasks/{id}` | Get one task | 200 | 404 |
| POST | `/tasks` | Create a task (`{"title": "..."}`) | 201 | 400 (empty/missing title) |
| PUT | `/tasks/{id}` | Update title and/or done | 200 | 400, 404 |
| DELETE | `/tasks/{id}` | Delete a task | 204 | 404 |

## Example

```
$ curl -i http://localhost:8000/tasks/1
HTTP/1.1 200 OK
content-type: application/json

{"id":1,"title":"Buy milk","done":false}
```

## Swagger UI

Full CRUD cycle tested via "Try it out" at `/docs`:

![Swagger UI](docs/swagger.jpg)

## Persistence proof

1. `docker compose up -d`, created/updated tasks via curl (marked task 1 done, deleted a temp task).
2. `docker compose restart` — both containers restarted. `GET /tasks` still showed the changes.
3. `docker compose down` (containers fully removed, network torn down) then `docker compose up -d` (containers recreated from scratch). `GET /tasks` still showed the same data — the `pgdata` named volume, not the container filesystem, is what survives.

## Mortality experiment (A1, in-memory)

Created a few tasks, restarted the server, `GET /tasks` came back with only the original 3 seed tasks. Data lived in a Python list in process memory — once the process exited, that memory was gone. That's exactly what A2's Postgres swap fixes.
