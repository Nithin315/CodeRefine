import os
import requests
import bcrypt

from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from store import user_tokens

load_dotenv()

router = APIRouter()

CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")

# -----------------------------
# TEMP USER DATABASE (Hackathon)
# -----------------------------
fake_users_db = {}

# -----------------------------
# Request Models
# -----------------------------
class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str


# =====================================================
# ✅ EMAIL SIGNUP
# =====================================================
@router.post("/auth/email/signup")
def email_signup(req: SignupRequest):

    if req.email in fake_users_db:
        raise HTTPException(status_code=400, detail="User already exists")

    hashed_pw = bcrypt.hashpw(req.password.encode(), bcrypt.gensalt())

    fake_users_db[req.email] = {
        "name": req.name,
        "password": hashed_pw
    }

    return {"status": "✅ Signup successful"}


# =====================================================
# ✅ EMAIL LOGIN
# =====================================================
@router.post("/auth/email/login")
def email_login(req: LoginRequest):

    user = fake_users_db.get(req.email)

    if not user:
        raise HTTPException(status_code=400, detail="User not found")

    if not bcrypt.checkpw(req.password.encode(), user["password"]):
        raise HTTPException(status_code=400, detail="Invalid password")

    return {"status": "✅ Login successful"}


# =====================================================
# ✅ GITHUB LOGIN
# =====================================================
@router.get("/auth/github/login")
def github_login():
    github_url = (
        "https://github.com/login/oauth/authorize"
        f"?client_id={CLIENT_ID}"
        "&scope=repo"
    )
    return RedirectResponse(github_url)


# =====================================================
# ✅ GITHUB CALLBACK
# =====================================================
@router.get("/auth/github/callback")
def github_callback(code: str):

    token_url = "https://github.com/login/oauth/access_token"

    response = requests.post(
        token_url,
        headers={"Accept": "application/json"},
        data={
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "code": code,
        },
    )

    token_json = response.json()
    access_token = token_json.get("access_token")

    if not access_token:
        return {"error": "Token not received", "response": token_json}

    user_tokens["current_user"] = access_token

    return RedirectResponse("http://127.0.0.1:5500/dashboard.html")
