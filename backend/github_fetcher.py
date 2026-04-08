import httpx
import os
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS = {
    "Accept": "application/vnd.github+json",
}
if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


def parse_github_url(url: str) -> tuple[str, str]:
    # Turns "https://github.com/owner/repo" into ("owner", "repo")
    parts = url.rstrip("/").split("/")
    return parts[-2], parts[-1]


def fetch_file_tree(owner: str, repo: str) -> list[dict]:
    # Gets the top-level file/folder list
    url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1"
    response = httpx.get(url, headers=HEADERS, follow_redirects=True)
    response.raise_for_status()
    tree = response.json().get("tree", [])
    # Filter to source files only, skip common noise
    skip_prefixes = ("node_modules", ".git", "dist", "build", "__pycache__", ".next")
    skip_extensions = (".lock", ".png", ".jpg", ".svg", ".ico", ".woff", ".ttf")
    files = [
        item for item in tree
        if item["type"] == "blob"
        and not any(item["path"].startswith(p) for p in skip_prefixes)
        and not any(item["path"].endswith(e) for e in skip_extensions)
    ]
    return files


def fetch_file_content(owner: str, repo: str, path: str) -> str:
    import base64
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    response = httpx.get(url, headers=HEADERS, follow_redirects=True)
    response.raise_for_status()
    data = response.json()
    if data.get("encoding") == "base64":
        return base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
    return ""


def fetch_repo_context(github_url: str) -> dict:
    owner, repo = parse_github_url(github_url)

    # Get file tree
    files = fetch_file_tree(owner, repo)

    # Grab README if it exists
    readme_content = ""
    readme_candidates = ["README.md", "readme.md", "README.txt"]
    for candidate in readme_candidates:
        if any(f["path"] == candidate for f in files):
            readme_content = fetch_file_content(owner, repo, candidate)
            break

    # Grab content of up to 10 source files, capped at 300 lines each
    file_contents = {}
    count = 0
    for f in files:
        if count >= 10:
            break
        path = f["path"]
        # Prioritize meaningful source files
        if path.endswith((".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rs")):
            try:
                content = fetch_file_content(owner, repo, path)
                lines = content.splitlines()[:300]
                file_contents[path] = "\n".join(lines)
                count += 1
            except Exception:
                continue

    return {
        "owner": owner,
        "repo": repo,
        "file_tree": [f["path"] for f in files],
        "readme": readme_content,
        "file_contents": file_contents,
    }