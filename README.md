# Fusemachine AI Fellowship — Week 2 Assignment

This project implements the Week 2 assignment tasks in order:
1. Task 1 — PostgreSQL setup with Docker
2. Task 2 — Customer API using FastAPI
3. Task 3 — Modular count endpoints and concurrency

## Files
- `docker-compose.yml` — starts PostgreSQL and loads `app/sql/seed.sql`
- `app/sql/seed.sql` — creates tables and populates sample data
- `.env` — database credentials and host config
- `customer_api/` — application package
  - `database.py` — DB connection management
  - `schemas.py` — Pydantic request/response models
  - `crud.py` — CRUD and count query helpers
  - `routers/` — FastAPI routes and concurrency dashboard
  - `app.py` — FastAPI app definition
- `main.py` — root application launcher
- `requirements.txt` — Python dependencies

## Setup
1. Activate the virtual environment:
   ```bash
   source .venv/bin/activate
   ```
2. Install dependencies (if not already installed):
   ```bash
   pip install -r requirements.txt
   ```

## Task 1 — PostgreSQL Setup with Docker
1. Ensure `.env` is present and contains the database credentials.
2. Start the database container:
   ```bash
   docker compose up -d
   ```
3. Verify the DB is running:
   ```bash
   docker compose ps
   ```
4. The database is initialized automatically using `app/sql/seed.sql`.

## Task 2 — Customer API
1. Start the FastAPI server from the project root:
   ```bash
   uvicorn main:app --reload
   ```
2. Open the API docs in your browser:
   - http://127.0.0.1:8000/docs
3. Example customer endpoints:
   - `GET /customers/`
   - `GET /customers/{customerNumber}`
   - `POST /customers/`
   - `PUT /customers/{customerNumber}`
   - `DELETE /customers/{customerNumber}`

## Task 3 — Modularity & Concurrency
### Endpoints added
- `GET /customers/count`
- `GET /orders/count`
- `GET /products/count`
- `GET /employees/count`
- `GET /offices/count`
- `GET /payments/count`
- `GET /orderdetails/count`
- `GET /productlines/count`
- `GET /overall_counts`

### Behavior
- Each `/.../count` endpoint returns a single record count.
- `/overall_counts` runs all count queries concurrently using `asyncio.gather()`.

### Example
```bash
curl http://127.0.0.1:8000/overall_counts
```

## Notes
- The API uses the root `.env` file for database configuration.
- The root `main.py` launches the FastAPI app directly using `uvicorn.run(app, ...)`.
- Logging is enabled and writes to `app.log`.
