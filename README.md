# 🎳 Bowling Score API

A simple, multi-user **FastAPI** service for calculating bowling scores frame-by-frame.

It supports:
- ✅ Strikes (`"X"`)
- ✅ Spares (`"/"`)
- ✅ Open frames (`0–9`)
- ✅ The 10th-frame bonus logic
- ✅ Partial games (returns `null` for incomplete frames)

---

## 🚀 Quick Start

### 1️⃣ Clone the repo
```bash
git clone https://github.com/yourusername/bowling-score-api.git
cd bowling-score-api
```

### 2️⃣ Install dependencies

**Or using Poetry:**
```bash
poetry install
```

### 3️⃣ Run the server
```bash
uvicorn app.main:app --reload
```

Server starts at:  
👉 http://127.0.0.1:8000

---

## 🧠 API Overview

### **POST** `/score`

**Request Body**
{
  "user_id": "alice",
  "rolls": [4, 5, "X", 8, 1]
}

**Response**
{
  "user_id": "alice",
  "rolls": [4, 5, "X", 8, 1],
  "frame_scores": [9, 19, 9]
}

### **GET** `/scores`

**Response**
{
  "alice": [9, 19, 9],
  "bob": [15, 7]
}

---

## 🧩 Example Scenarios

### ✅ Open Frames
{ "rolls": [4, 5, 6, 3] }
→ [9, 9]

### ✅ Spare
{ "rolls": [7, "/", 5, 2] }
→ [15, 7]

### ✅ Strike
{ "rolls": ["X", 7, 2] }
→ [19, 9]

### ✅ Perfect Game
{ "rolls": ["X", "X", "X", "X", "X", "X", "X", "X", "X", "X", "X", "X"] }
→ [30, 30, 30, 30, 30, 30, 30, 30, 30, 30]

---

## 📂 Bruno Collection

A Bruno collection named `bowling_api_collection` has been added for testing these REST API endpoints.

---

## 🧪 Run Tests

```bash
poetry run pytest tests/test_integrations_bowling_api.py
```

---


## 🧩 File Structure

BowlingScoreApp/
├── app/
│   ├── __init__.py
│   ├── bowling.py              # Core OOP bowling scoring logic
│   ├── main.py                 # FastAPI app with /score/ and /scores/ endpoints
│── tests/
│   ├── __init__.py
│   └── test_integrations_bowling_api.py  # Integration tests for REST endpoints
│
├── bowling_api_collection/
│   ├── bruno.json                      # Bruno API collection config
│   ├── get score with open frame - new user.bru
│   ├── get score with spare.bru
│   ├── get score with strike.bru
│   └── get scores - all users.bru
│
├── pyproject.toml              # Poetry configuration & dependencies
├── poetry.lock                 # Poetry lock file
├── README.md                   # Project documentation


## 🧰 Tech Stack

- **Python 3.11+**
- **FastAPI** — lightweight web framework
- **Uvicorn** — ASGI web server
- **Pydantic v2** — data validation
- **Typing** — modern type hints for clarity

---

## 🧑‍💻 Example Run

Start the server and open the interactive docs:
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)



## 🚀 Future Improvements & Scalability

While the current implementation works perfectly for demos and small-scale testing, it stores all user games in memory using a Python dictionary:

games: Dict[str, BowlingGame] = {}


This is simple and fast, but it introduces some limitations and potential improvements:

## 1️⃣ Memory Management & Persistence
Problem

Every new user’s BowlingGame object lives in memory until the app restarts.

Large numbers of users (or long-running sessions) can cause memory bloat.

All data is lost when the process restarts or crashes.

## Improvements

Use a persistent store instead of in-memory:

✅ Redis (best choice for caching active games)
Store serialized game states (like JSON) keyed by user_id.
You can set a TTL (time-to-live) so idle sessions automatically expire.

🧱 PostgreSQL / AlloyDB (best for long-term game history)
Store completed games or user score history.

Example Redis approach:

import redis, json
redis_client = redis.Redis(host="localhost", port=6379, decode_responses=True)

# Save game
redis_client.setex(f"game:{user_id}", 3600, json.dumps(game.rolls))

# Load game
rolls = json.loads(redis_client.get(f"game:{user_id}"))

## 2️⃣ User Session Lifecycle
Problem

No expiration — once a user plays, their data stays in memory forever.

Memory grows linearly with the number of users.

## Improvements

Add automatic cleanup:

Track a timestamp when a user last submitted rolls.

Periodically remove inactive users (e.g. every 10 minutes).

Use a background scheduler like APScheduler to prune inactive sessions:

from datetime import datetime, timedelta

user_sessions = {"alice": {"game": BowlingGame(), "last_active": datetime.now()}}

def cleanup_sessions():
    cutoff = datetime.now() - timedelta(minutes=10)
    for user_id, data in list(user_sessions.items()):
        if data["last_active"] < cutoff:
            del user_sessions[user_id]

## 3️⃣ Concurrency and Thread Safety
Problem

If deployed with multiple workers (e.g., Gunicorn + Uvicorn), each worker has its own games dict.

Users might hit different workers → inconsistent state.

Improvements

Use a shared store (Redis or database) instead of local memory.

This ensures data consistency across all instances.