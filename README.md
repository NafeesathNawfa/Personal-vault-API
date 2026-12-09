# Personal Vault API

A lightweight, local REST API built with **Python 3**, **FastAPI**, **Uvicorn**, and **SQLite (`sqlite3`)** to store, filter, search, and export personal ideas, notes, and college deadlines.

## Features

- **Full CRUD Persistence:** Create, read, update, and delete vault items stored locally in `vault.db`.
- **Request Validation:** Validates incoming payloads (`title`, `category`, `status`, `priority`) using **Pydantic** models and returns standard HTTP status codes (`201`, `400`, `404`, `422`).
- **Multi-Field Filtering & Keyword Search:** Combine exact filters (`category`, `status`, `priority`) with partial title matching (`search` via SQL `LIKE`).
- **Status-First Priority Sorting:** Groups `"pending"` items at the top and orders results by `priority` (`ASC` or `DESC`).
- **One-Click CSV Export:** Generates and downloads `vault_data.csv` in memory using Python's `csv` and `io.StringIO` modules.
- **Interactive API Docs:** Built-in Swagger UI available at `/docs`.

## Tech Stack

- **Language:** Python 3
- **Framework:** FastAPI
- **ASGI Server:** Uvicorn
- **Database:** SQLite (`sqlite3` standard library)

## Getting Started

### 1. Clone the Repository
```bash
git clone https://github.com/NafeesathNawfa/Personal-vault-API.git
cd Personal-vault-API
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv venv
```
- **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 3. Install Dependencies
```bash
python -m pip install -r requirements.txt
```

### 4. Run the Server
```bash
uvicorn main:app --reload
```
Open **http://127.0.0.1:8000/docs** in your browser to test all endpoints interactively. A fresh `vault.db` SQLite database is created automatically on startup.

## API Endpoints

| Method | Endpoint | Description | Query / Body Parameters |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Health check / welcome message | None |
| `GET` | `/items/` | List all items (pending items first) | `category`, `status`, `priority`, `search`, `order_by` (`ASC` / `DESC`) |
| `GET` | `/items/export` | Download all items as `vault_data.csv` | None |
| `GET` | `/items/{item_id}` | Retrieve a single item by ID | Path: `item_id` (`int`) |
| `POST` | `/items/` | Create a new vault item (`201 Created`) | JSON body: `title`, `category`, `status` (default `"pending"`), `priority` |
| `PUT` | `/items/{item_id}` | Update an existing item by ID | Path: `item_id` (`int`) + JSON body |
| `DELETE` | `/items/{item_id}` | Delete an item by ID | Path: `item_id` (`int`) |

### Example Request Body (`POST /items/`)
```json
{
  "title": "Submit OS Lab Record",
  "category": "college",
  "status": "pending",
  "priority": 1
}
```
