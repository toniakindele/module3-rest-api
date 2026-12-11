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


---

# Module 3 REST APIs Python FastAPI track
Choose this track OR Java Spring Boot. The Module 2 React frontend connects in Phase 2.

## Setup and run
Use Python 3.10 or later. Recommended classroom version: Python 3.11 or 3.12.
Open the extracted folder containing requirements.txt. Create an isolated environment:

macOS or Linux:
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --port 8080
```
Windows PowerShell:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --port 8080
```
If activation is restricted, use .venv\Scripts\python.exe directly for the pip, uvicorn,
and pytest commands; no execution-policy change is required.
Internet is needed to install dependencies. The requirements use compatible version ranges;
instructors can distribute a pinned freeze from a verified classroom environment.
Visit http://localhost:8080/api/hello. Stop with Ctrl+C and restart after edits.
Activate the environment in a second terminal, then run automated tests:

```sh
python -m pytest -v
```

## Files to edit
- app/main.py: TODO 1–5, greeting, route decorators, store calls, status 201.
- tests/test_store.py: two unit test templates, using IdeaStore directly.
- tests/test_api.py: POST API test using TestClient and a fresh app per test.
- SUBMISSION.md: evidence and reflection.
app/models.py supplies Pydantic models; app/store.py supplies temporary storage.
Python model type annotations tell FastAPI to read and validate the JSON body.
The supplied exception handler makes invalid JSON/input return 400 in both tracks.

## Shared Phase 1 assignment
1. Personalize GET /api/hello; keep its message key.
2. Complete GET /api/ideas: 200 with a JSON array, initially two seed ideas.
3. Complete POST /api/ideas: receive title/category JSON, store an idea, return 201 with id/title/category.
4. Verify blank fields and malformed JSON return 400 and do not change the list.
5. Complete two unit test TODOs: stored title/category and distinct ids for two new ideas.
6. Complete the POST API test TODO. Remove every required skip/disabled annotation and placeholder failure.
7. Import postman/Module3_Phase1.postman_collection.json into Postman and run requests 1–7 in order.
8. Restart the server and confirm GET returns only the two seed ideas again.
9. Complete SUBMISSION.md and submit your chosen project with evidence. Do one backend track only.

## Postman instructions
Import the collection JSON via Import > Files. Open the collection's Variables tab:
baseUrl is http://localhost:8080 for both tracks. Send requests in numbered order or use
Collection Runner. For a POST request inspect Body > raw > JSON and the Content-Type header.
Inspect the status, JSON response, and Test Results. The collection has assertions for valid
creation and unchanged data after invalid requests. These tests check a running API;
they do not replace unit tests. Do not send other POST requests between steps 4 and 7.
Restart behavior is a separate manual check. Expected errors are 400, regardless of track.

## Test expectations
The supplied seed-store unit test and greeting API test are complete examples.
The two unit test templates and one POST API test template are intentionally disabled/skipped.
The initial suite can pass while skipping work. Your final suite must have all required tests
enabled and passing. Unit tests construct IdeaStore directly; API tests exercise HTTP routing
and JSON through an in-process client. No live server is required for automated tests.

## Input and response contract
Request: {"title":"Start a robotics club","category":"clubs"}
Response after a fresh start: {"id":3,"title":"Start a robotics club","category":"clubs"}
Title and category must be nonblank; maximum lengths are 80 and 30 respectively.
The server assigns ids. A GET returns an array. No custom error body is required.
Missing mappings/decorators return 404; mapped placeholder handlers return 501.

## Troubleshooting
Connection refused: start the server and check baseUrl. 404: check route mapping and restart.
501: replace the handler placeholder. 405: check the method. 415: select JSON and its content type.
Java blank input accepted: check @Valid. Port busy: stop the other server; run only one track at a time.
If using a different port, change Postman's baseUrl and all other request URLs.
Python's usual validation status is 422; the supplied handler deliberately maps it to 400
for the shared classroom contract. Do not remove that handler.

## Scope and later phases
Phase 1: one API track, Postman checks, unit tests, an API test, and evidence.
Phase 2: connect the Module 2 React frontend using fetch; handle loading/errors and scoped CORS.
Phase 3: persistence and more operations. Memory data resets when the server restarts.
Suggested effort: 90–120 minutes after setup. Instructor supplies due date and collaboration policy.

## Official references
https://fastapi.tiangolo.com/tutorial/body/
https://fastapi.tiangolo.com/tutorial/testing/
https://fastapi.tiangolo.com/tutorial/body-fields/
