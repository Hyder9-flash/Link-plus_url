import mysql.connector
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from auth import hash_password, verify_password, create_token, get_current_user
from db import get_db
from base62 import make_smart_code

app = FastAPI()

# Serve the frontend
app.mount("/static", StaticFiles(directory="static"), name="static")


class URLRequest(BaseModel):
    url: str


class AuthRequest(BaseModel):
    username: str
    password: str


@app.get("/")
def read_index():
    return FileResponse("static/index.html")


# --- AUTH ROUTES ---

@app.post("/api/register")
def register(req: AuthRequest):
    clean_username = req.username.strip().lower()
    if not clean_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username cannot be empty",
        )

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check if account already exists (case-insensitive)
        cursor.execute(
            "SELECT id FROM users WHERE LOWER(username) = %s",
            (clean_username,),
        )
        if cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An account with this username already exists",
            )

        pw_hash = hash_password(req.password)
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (clean_username, pw_hash),
        )
        conn.commit()
        user_id = cursor.lastrowid
        token = create_token(user_id, clean_username)
        return {
            "message": "User registered successfully",
            "access_token": token,
            "token_type": "bearer",
            "username": clean_username,
        }
    except mysql.connector.IntegrityError:
        conn.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this username already exists",
        )
    finally:
        cursor.close()
        conn.close()


@app.post("/api/login")
def login(req: AuthRequest):
    clean_username = req.username.strip().lower()
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, username, password_hash FROM users WHERE LOWER(username) = %s",
            (clean_username,),
        )
        user = cursor.fetchone()
        if not user or not verify_password(req.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )

        token = create_token(user["id"], user["username"])
        return {
            "access_token": token,
            "token_type": "bearer",
            "username": user["username"],
        }
    finally:
        cursor.close()
        conn.close()


# --- PROTECTED URL ROUTES ---

@app.post("/shorten")
def shorten_url(req: URLRequest, current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO urls (original_url, user_id, username) VALUES (%s, %s, %s)",
            (req.url, current_user["id"], current_user["username"]),
        )
        url_id = cursor.lastrowid
        short_code = make_smart_code(req.url, url_id)
        cursor.execute(
            "UPDATE urls SET short_code = %s WHERE id = %s",
            (short_code, url_id),
        )
        conn.commit()
        return {
            "short_code": short_code,
            "original_url": req.url,
            "username": current_user["username"],
        }
    finally:
        cursor.close()
        conn.close()


@app.get("/api/stats")
def get_stats(current_user: dict = Depends(get_current_user)):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT
                ROW_NUMBER() OVER (ORDER BY created_at DESC) AS sr_no,
                username,
                short_code,
                original_url,
                clicks,
                created_at
            FROM urls
            WHERE username = %s
            ORDER BY created_at DESC
            """,
            (current_user["username"],),
        )
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


# --- PUBLIC REDIRECT ROUTE (Keep at the bottom!) ---

@app.get("/{short_code}")
def redirect_url(short_code: str):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT original_url FROM urls WHERE short_code = %s",
            (short_code,),
        )
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Short URL not found")

        cursor.execute(
            "UPDATE urls SET clicks = clicks + 1 WHERE short_code = %s",
            (short_code,),
        )
        conn.commit()
        return RedirectResponse(url=row["original_url"], status_code=302)
    finally:
        cursor.close()
        conn.close()