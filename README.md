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
url_shorten/
├── static/
│   └── index.html       # Frontend UI
├── auth.py              # Password hashing, JWT creation & verification
├── base62.py            # Base62 encoding & smart slug generator
├── db.py                # MySQL connection using environment variables
├── main.py              # FastAPI routes (auth, shorten, stats, redirect)
├── .env.example         # Sample environment variables template
├── .gitignore           # Protects .env and local cache files
├── requirements.txt     # Python dependencies
└── README.md
