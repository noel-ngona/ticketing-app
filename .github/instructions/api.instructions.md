---
description: "Use when writing FastAPI code, use cases, repositories, domain entities, tests, or anything under apps/api/. Enforces Clean Architecture (domain/application/infrastructure/presentation) and Test-Driven Development with pytest + pytest-asyncio + httpx."
applyTo: "apps/api/**"
---

# FastAPI — Clean Architecture & TDD

## Architecture Overview

This API enforces a strict **4-layer Clean Architecture**. Dependencies flow inward only — outer layers depend on inner layers, never the reverse.

```
domain  ←  application  ←  infrastructure
                ↓
          presentation (FastAPI)
```

| Layer             | Responsibility                               | Allowed Dependencies            |
| ----------------- | -------------------------------------------- | ------------------------------- |
| `domain/`         | Entities, value objects, domain exceptions   | Nothing (pure Python)           |
| `application/`    | Use cases, port interfaces (abstract), DTOs  | `domain/` only                  |
| `infrastructure/` | Concrete adapters (DB, external APIs)        | `application/ports/`, `domain/` |
| `presentation/`   | FastAPI routers, Pydantic schemas, DI wiring | `application/`, `domain/`       |

## Directory Structure

```
apps/api/
├── domain/
│   ├── entities/          # Core business objects (no framework deps)
│   ├── value_objects/     # Immutable types (e.g. Email, TicketId)
│   └── exceptions/        # Domain-specific exceptions
├── application/
│   ├── use_cases/         # One class per use case (e.g. CreateTicket, CloseTicket)
│   ├── ports/             # Abstract base classes for infrastructure contracts
│   └── dtos/              # Input/output data transfer objects
├── infrastructure/
│   ├── repositories/      # Concrete DB implementations of application/ports/
│   └── adapters/          # External service clients (email, AI, etc.)
├── presentation/
│   ├── routers/           # FastAPI APIRouter modules
│   ├── schemas/           # Pydantic request/response models
│   └── dependencies.py    # FastAPI Depends() wiring
├── tests/
│   ├── unit/              # domain/ and application/ — no I/O, no framework
│   ├── integration/       # infrastructure/ — real or containerised DB
│   └── e2e/               # presentation/ — httpx AsyncClient against live app
└── main.py
```

## Layer Rules

### `domain/`

- No imports from FastAPI, SQLAlchemy, Pydantic, or any framework.
- Entities are plain Python dataclasses or classes.
- Raise domain exceptions (`domain/exceptions/`) — never HTTP exceptions.

### `application/`

- One use case = one class with a single `async def execute(...)` method.
- Define port interfaces as abstract base classes in `application/ports/`; never import concrete adapters.
- DTOs are plain dataclasses or Pydantic `BaseModel` — no ORM models here.

### `infrastructure/`

- Implement every port interface defined in `application/ports/`.
- All DB session/connection management lives here.
- Raise domain exceptions on business-rule violations; let infrastructure exceptions propagate otherwise.

### `presentation/`

- Routers call use cases only — zero business logic allowed in routers.
- Map between Pydantic schemas and DTOs here.
- Wire concrete implementations via `dependencies.py` using `fastapi.Depends`.
- HTTP exception mapping (`domain/exceptions/` → HTTP status codes) lives in routers or exception handlers registered in `main.py`.

## Test-Driven Development

**Always write the failing test first, then implement.**

```
1. Write a failing test that describes the desired behavior (red)
2. Write the minimum code to make it pass (green)
3. Refactor while keeping tests green (refactor)
```

### Test File Mirroring

Every source file has a corresponding test file:

```
domain/entities/ticket.py          → tests/unit/domain/entities/test_ticket.py
application/use_cases/create_ticket.py → tests/unit/application/use_cases/test_create_ticket.py
infrastructure/repositories/ticket_repo.py → tests/integration/infrastructure/test_ticket_repo.py
presentation/routers/tickets.py    → tests/e2e/presentation/test_tickets_router.py
```

### Naming Convention

```python
# test_<behavior>_when_<condition>
def test_creates_ticket_when_valid_input(): ...
def test_raises_not_found_when_ticket_missing(): ...
async def test_returns_422_when_title_is_empty(): ...
```

### Test Types by Layer

| Layer             | Test Type   | Tools                                  | Isolation                            |
| ----------------- | ----------- | -------------------------------------- | ------------------------------------ |
| `domain/`         | Unit        | `pytest`                               | No mocks needed                      |
| `application/`    | Unit        | `pytest` + `unittest.mock`             | Stub/mock port interfaces            |
| `infrastructure/` | Integration | `pytest` + real test DB                | Isolated test DB, rollback each test |
| `presentation/`   | E2E         | `pytest-asyncio` + `httpx.AsyncClient` | Full app, mocked infrastructure      |

### E2E Test Pattern

```python
import pytest
from httpx import AsyncClient, ASGITransport
from main import app

@pytest.mark.asyncio
async def test_create_ticket_returns_201():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/tickets", json={"title": "Login broken"})
    assert response.status_code == 201
```

### Run Tests

```bash
cd apps/api
pytest --cov=. --cov-report=term-missing -v
```

## Test Dependencies

Add to `requirements.txt` (dev):

```
pytest
pytest-asyncio
httpx
pytest-cov
```
