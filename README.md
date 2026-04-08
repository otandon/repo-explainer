# Repo Explainer

Paste any public GitHub URL and get an instant plain-English breakdown powered by Claude.

**Live demo:** https://repo-explainer-eight.vercel.app

## What it does

- **Summary** — plain-English explanation of what the repo does, the tech stack, and architecture
- **Onboarding** — step-by-step instructions to clone and run the project locally
- **Code Review** — honest assessment of code quality with concrete suggestions

## Tech stack

- **Frontend:** Next.js, Tailwind CSS, deployed on Vercel
- **Backend:** Python, FastAPI, deployed on Render
- **AI:** Anthropic Claude API
- **Data:** GitHub REST API

## How it works

1. User pastes a GitHub URL
2. Backend fetches the file tree, README, and up to 10 source files via GitHub API
3. Context is sent to Claude with a structured prompt
4. Claude returns a JSON object with summary, onboarding doc, and code review
5. Frontend renders the result in a tabbed UI

## Running locally

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

Add a `.env` file in `backend/` with:
```
ANTHROPIC_API_KEY=your_key
GITHUB_TOKEN=your_token
```