import os
import base64
import requests

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse


from store import user_tokens
from auth import router as auth_router


# =====================================================
# 🚀 INIT FASTAPI
# =====================================================

app = FastAPI(title="CodeRefine AI Agent 🚀")


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)

# =====================================================
# 🔑 LOAD GROQ API
# =====================================================

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("❌ GROQ_API_KEY missing in .env file")

client = Groq(api_key=api_key)


# =====================================================
# 📦 MODELS
# =====================================================

class CodeRequest(BaseModel):
    code: str
    language: str  # ANY language from frontend


class RepoRequest(BaseModel):
    repo_url: str


class FileRequest(BaseModel):
    repo_url: str
    file_path: str


class PushRequest(BaseModel):
    repo_url: str
    file_path: str
    new_code: str
    commit_message: str = "AI CodeRefine Update"


# =====================================================
# 🔧 HELPERS
# =====================================================

def extract_repo_name(repo_url: str):
    repo_url = repo_url.strip()

    if repo_url.endswith(".git"):
        repo_url = repo_url[:-4]

    if repo_url.startswith("https://github.com/"):
        repo_url = repo_url.replace("https://github.com/", "")

    return repo_url.strip("/")


def get_default_branch(repo_name: str, token: str):
    repo_info = requests.get(
        f"https://api.github.com/repos/{repo_name}",
        headers={"Authorization": f"token {token}"}
    )

    if repo_info.status_code != 200:
        raise HTTPException(status_code=400, detail="Invalid repository")

    return repo_info.json().get("default_branch", "main")


# =====================================================
# 🏠 ROOT
# =====================================================

@app.get("/")
def serve_dashboard():
    return FileResponse(os.path.join(BASE_DIR, "dashboard.html"))


# =====================================================
# 🤖 REVIEW CODE (Supports ANY language)
# =====================================================

@app.post("/review")
async def review_code(request: CodeRequest):

    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty")

    prompt = f"""
You are an expert software engineer.

Review this {request.language} code.
Detect:
- Bugs
- Security issues
- Performance problems
- Bad practices

Return clean markdown.

Structure:

### 🔴 Critical Issues
### 🟠 High Priority
### 🟡 Medium Priority
### 🟢 Low Priority

Code:
{request.code}
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=1500,
    )

    return {
        "review": completion.choices[0].message.content.strip()
    }


# =====================================================
# ✨ REWRITE CODE (Language Agnostic)
# =====================================================

@app.post("/rewrite")
async def rewrite_code(request: CodeRequest):

    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty")

    prompt = f"""
You are an expert refactoring assistant.

Improve this {request.language} code.

Rules:
- Do NOT change structure
- Do NOT add wrappers
- Do NOT add new features
- Only fix bugs and improve readability
- Return ONLY improved code

Code:
{request.code}
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=2000,
    )

    return {
        "rewritten": completion.choices[0].message.content.strip()
    }


# =====================================================
# 📂 LIST ALL FILES (Recursive)
# =====================================================

@app.post("/github-files")
async def github_files(request: RepoRequest):

    token = user_tokens.get("current_user")
    if not token:
        return {"error": "❌ Please login with GitHub first"}

    repo_name = extract_repo_name(request.repo_url)
    branch = get_default_branch(repo_name, token)

    def get_files(path=""):
        url = f"https://api.github.com/repos/{repo_name}/contents/{path}?ref={branch}"
        res = requests.get(url, headers={"Authorization": f"token {token}"})

        if res.status_code != 200:
            return []

        files = []
        for item in res.json():
            if item["type"] == "file":
                files.append(item["path"])
            elif item["type"] == "dir":
                files.extend(get_files(item["path"]))
        return files

    return {"files": get_files()}


# =====================================================
# 📄 LOAD FILE CONTENT
# =====================================================

@app.post("/github-file-content")
async def github_file_content(request: FileRequest):

    token = user_tokens.get("current_user")
    if not token:
        return {"error": "❌ Please login with GitHub first"}

    repo_name = extract_repo_name(request.repo_url)
    branch = get_default_branch(repo_name, token)

    # IMPORTANT: encode path safely
    encoded_path = requests.utils.quote(request.file_path)

    url = f"https://api.github.com/repos/{repo_name}/contents/{encoded_path}?ref={branch}"

    res = requests.get(
        url,
        headers={"Authorization": f"token {token}"}
    )

    if res.status_code != 200:
        return {
            "error": "File not found",
            "details": res.json()
        }

    data = res.json()
    content = base64.b64decode(data["content"]).decode()

    return {
        "content": content,
        "sha": data["sha"],
        "branch": branch,
        "path": request.file_path
    }


# =====================================================
# 🚀 PUSH FILE (Fixed Branch Support)
# =====================================================

@app.post("/github-push")
async def github_push(request: PushRequest):

    token = user_tokens.get("current_user")
    if not token:
        return {"error": "❌ Please login with GitHub first"}

    repo_name = extract_repo_name(request.repo_url)
    branch = get_default_branch(repo_name, token)

    encoded_path = requests.utils.quote(request.file_path)

    url = f"https://api.github.com/repos/{repo_name}/contents/{encoded_path}"

    # Get SHA
    file_res = requests.get(
        f"{url}?ref={branch}",
        headers={"Authorization": f"token {token}"}
    )

    if file_res.status_code != 200:
        return {"error": "File not found", "details": file_res.json()}

    sha = file_res.json()["sha"]

    encoded_content = base64.b64encode(request.new_code.encode()).decode()

    payload = {
        "message": request.commit_message,
        "content": encoded_content,
        "sha": sha,
        "branch": branch
    }

    push_res = requests.put(
        url,
        headers={"Authorization": f"token {token}"},
        json=payload
    )

    if push_res.status_code not in [200, 201]:
        return {"error": push_res.json()}

    return {"status": "✅ File pushed successfully 🚀"}
