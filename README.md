# FastAPI + MySQL URL Shortener

A secure, full-stack URL shortener built with **FastAPI**, **MySQL**, **JWT Authentication**, and **Base62 smart slug generation**. 
Each user gets an isolated dashboard to shorten links .
---

## Features

- **JWT Authentication:** Secure signup and login with hashed passwords and bearer token protection.
- **Unique Accounts:** Case-insensitive duplicate username prevention enforced in both FastAPI (`409 Conflict`) and MySQL (`UNIQUE NOT NULL`).
- **Smart Base62 Slugs:** Generates readable, collision-free short codes combining the URL's domain name with a Base62-encoded database ID (`make_smart_code`).
- **Per-User Data Isolation:** Stores each owner's `username` alongside `user_id` and filters dashboard queries strictly by the logged-in user.
- **Clean Serial Numbering:** Uses SQL `ROW_NUMBER()` so every user's stats table starts cleanly at `1, 2, 3...` regardless of deleted rows or other users.
- **Live Click Tracking:** Automatically increments click counts in MySQL every time a short link is visited.
- **Environment-Based Config:** Database credentials and `SECRET_KEY` are loaded securely from `.env` (never hardcoded).

---

## Tech Stack

- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **Database:** MySQL (`mysql-connector-python`)
- **Security:** JWT (`auth.py`), `python-dotenv`
- **Frontend:** HTML/CSS/JS served via FastAPI (`static/index.html`)

---

## Project Structure
## Project Structure

| File / Folder | Purpose |
| :--- | :--- |
| `main.py` | FastAPI app with auth, shorten, stats, and redirect routes |
| `auth.py` | Password hashing, JWT creation, and bearer token verification |
| `base62.py` | Base62 encoding and smart domain-based slug generator |
| `db.py` | MySQL database connection loaded from environment variables |
| `static/index.html` | Frontend UI for signup, login, shortening, and dashboard stats |
| `.env.example` | Template showing required environment variables |
| `.gitignore` | Keeps `.env` and Python cache files out of Git |
| `requirements.txt` | Project dependencies |
| `README.md` | Project documentation and setup guide |
