# Ideas Management Application

## Description
Toni's Campus Idea Board is a full-stack web application that allows students, campus clubs, and university community members to submit, browse, categorize, and manage ideas for campus improvements (such as clubs, environment, academics, technology, facilities, safety, career, and transit). Ideas are persisted in a SQLite database so submissions remain available across browser sessions and container restarts.

## Technologies
* **Backend:** Python 3, FastAPI, Uvicorn, Pydantic
* **Frontend:** React, Vite, HTML/CSS
* **Database:** SQLite (`sqlite3`)
* **Testing:** `pytest`, `httpx` (Backend API & Store tests), `node:test` (Frontend validation tests)
* **Containerization:** Docker, Docker Compose

## How to Run

### Option 1: Run Backend with Docker + React Frontend
1. **Clone the repository and navigate into the project directory:**
   ```bash
   git clone https://github.com/toniakindele/module3-rest-api
   cd module3-rest-api-main
   ```

2. **(Optional) Configure environment variables:**
   Copy `.env.example` to `.env` if running outside Docker (Docker Compose already sets `DATABASE_PATH`, `APP_ENV`, and `FRONTEND_ORIGIN`):
   ```bash
   cp .env.example .env
   ```

3. **Build and start the FastAPI backend container:**
   ```bash
   docker compose up --build -d
   ```
   * **Docker API Host URL:** `http://localhost:8081` (mapped from container port `8080` to host port `8081` via `8081:8080`)
   * **Persistent Database Path:** `/app/data/ideas.db` (stored in the `ideas-data` Docker volume)

4. **Start the React frontend in a separate terminal:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   * **Frontend URL:** `http://localhost:5173`

### Option 2: Run Backend Locally Without Docker
```bash
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
.\.venv\Scripts\Activate.ps1   # Windows PowerShell

# Install dependencies and start Uvicorn on port 8080
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8080
```
* **Local API Host URL:** `http://localhost:8080`
* **Local Database Path:** `data/ideas.db`

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/hello` | Health check and personalized welcome message |
| `GET` | `/api/ideas` | Retrieve all saved ideas |
| `GET` | `/api/ideas/{idea_id}` | Retrieve a single idea by its ID (`404` if not found) |
| `POST` | `/api/ideas` | Validate and create a new idea (`201 Created`) |
| `DELETE` | `/api/ideas/{idea_id}` | Delete an existing idea by its ID (`404` if not found) |

## How to Test

### Automated Backend Tests (`pytest`)
From the project root directory:
```bash
python -m pytest -v
```

### Automated Frontend Tests (`node:test`)
From the `frontend` directory:
```bash
cd frontend
node --test tests/validation.test.mjs
```

## Security and Error Handling
* **Input Validation (Pydantic & Client-Side):** Both `title` (`1–100` characters) and `category` (`1–50` characters) are validated on the frontend and backend, and whitespace-only strings are trimmed and rejected with `400 Bad Request` so malformed or empty records cannot enter the database.
* **SQL Injection Protection:** All SQLite `SELECT`, `INSERT`, and `DELETE` statements in `app/store.py` use parameterized queries (`?` placeholders) rather than string interpolation, preventing malicious user input from altering SQL commands.
* **Environment Variables & Secret Hygiene:** Configuration values (`DATABASE_PATH`, `APP_ENV`, `FRONTEND_ORIGIN`) are loaded from environment variables with `.env.example` provided as a template, while `.env`, `*.db`, `.venv/`, and `node_modules/` are excluded via `.gitignore` and `.dockerignore`.
* **Restricted CORS Policy:** FastAPI's `CORSMiddleware` is restricted to the specific frontend origin (`http://localhost:5173`), allowed HTTP methods (`GET`, `POST`, `DELETE`), and `Content-Type` header.
* **Safe Error Responses & Logging:** Database operations catch `sqlite3.Error` and log detailed tracebacks privately via Python's `logging` module while returning clean, user-friendly HTTP error messages (`400`, `404`, `500`) to clients without exposing internal stack traces.
* **Frontend Status & Error Feedback:** The React form uses an accessible `role="status"` region to clearly communicate success (`"Idea saved successfully!"`), invalid input (`"Please check your input."`), and backend connectivity failures (`"Unable to connect to the server."`).

## Docker Concepts Q&A

* **What is a Docker image?**  
  A Docker image is a read-only, standalone blueprint or template that packages everything an application needs to run—including the operating system layer, Python runtime, installed dependencies, and source code.

* **What is a Docker container?**  
  A Docker container is a live, runnable instance created from a Docker image. It runs as an isolated process on your machine with its own temporary writable filesystem and network configuration.

* **Why did your POST data disappear after replacing the container?**  
  Containers have an ephemeral (temporary) writable layer by default, and this API stores data in memory/container storage without a persistent Docker volume mounted. When `docker compose down` or a rebuild destroys and replaces the container, its writable filesystem and in-memory state are wiped, resetting the new container back to the clean initial state of the image.
---

### Database File Paths
* **Local database path:** `data/ideas.db` (relative to the project root, or overridden via the `DB_PATH` environment variable)
* **Docker container database path:** `/app/data/ideas.db` (backed by a persistent Docker volume)

---

### `ideas` Table Columns
Defined in `app/schema.sql`:
* **`id`** (`INTEGER PRIMARY KEY`): Auto-incrementing unique identifier for each idea.
* **`title`** (`TEXT NOT NULL CHECK(length(trim(title)) > 0)`): Non-empty title of the idea.
* **`category`** (`TEXT NOT NULL CHECK(length(trim(category)) > 0)`): Non-empty category name for the idea.

---

### How the Table Is Created & Preserved
* **Application code creating the table:** On startup, `create_app()` in `app/main.py` calls `initialize()`, which reads `app/schema.sql` and runs `conn.executescript(schema)` to create the `ideas` table if it does not already exist (and seeds the two starter ideas if the table is empty).
* **YAML setting preserving the database:** In `docker-compose.yml`, the **`volumes:`** mapping under the `api` service (mounting a named volume or host directory to `/app/data`) preserves `ideas.db` outside the container's ephemeral filesystem.

---

### Why Data Disappeared in Assignment 1 vs. Now
* **In Assignment 1:** `IdeaStore` stored ideas in a Python list (`self._ideas`) in the server's RAM. Whenever the Uvicorn process stopped or restarted, that memory was cleared and the list reset to its initial state.
* **Now:** `IdeaStore` in `app/store.py` writes every `INSERT` and `DELETE` directly to a SQLite database file (`data/ideas.db`) on disk—and in Docker, the `volumes:` configuration persists `/app/data` across container restarts and rebuilds.


