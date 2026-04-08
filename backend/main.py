from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from analyzer import analyze_repo
import httpx

app = FastAPI()

# This allows your frontend (running on a different port) to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    url: str

@app.get("/")
def root():
    return {"status": "ok"}

@app.post("/analyze")
def analyze(request: AnalyzeRequest):
    if not request.url.startswith("https://github.com/"):
        raise HTTPException(status_code=400, detail="Must be a valid GitHub URL")
    
    # Must have at least owner/repo in the URL
    parts = request.url.rstrip("/").split("/")
    if len(parts) < 5:
        raise HTTPException(status_code=400, detail="URL must be in the format https://github.com/owner/repo")
    
    try:
        result = analyze_repo(request.url)
        return result
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            raise HTTPException(status_code=404, detail="Repo not found. Make sure it's public.")
        elif e.response.status_code == 403:
            raise HTTPException(status_code=403, detail="GitHub rate limit hit. Try again in a minute.")
        else:
            raise HTTPException(status_code=500, detail=f"GitHub API error: {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))