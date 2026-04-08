import anthropic
import json
import os
from dotenv import load_dotenv
from github_fetcher import fetch_repo_context

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def build_context_string(repo_data: dict) -> str:
    lines = []

    lines.append(f"Repository: {repo_data['owner']}/{repo_data['repo']}")
    lines.append("\n--- FILE TREE ---")
    lines.append("\n".join(repo_data["file_tree"][:60]))

    if repo_data["readme"]:
        lines.append("\n--- README ---")
        lines.append(repo_data["readme"][:3000])

    if repo_data["file_contents"]:
        lines.append("\n--- SOURCE FILES ---")
        for path, content in repo_data["file_contents"].items():
            lines.append(f"\n## {path}\n{content}")

    return "\n".join(lines)


def analyze_repo(github_url: str) -> dict:
    print(f"Fetching repo: {github_url}")
    repo_data = fetch_repo_context(github_url)
    context = build_context_string(repo_data)

    prompt = f"""You are a senior software engineer analyzing a GitHub repository for a new teammate.

Here is the repository context:

{context}

Respond with ONLY a JSON object (no markdown, no backticks) with exactly these three keys:

{{
  "summary": "2-3 paragraph plain-English explanation of what this repo does, the tech stack, and the overall architecture",
  "onboarding": "Step-by-step instructions for how a new developer would clone, install, and run this project locally. Be specific based on the actual files you see.",
  "code_review": "A honest 2-3 paragraph code quality assessment. Call out what's done well, any notable patterns, and 2-3 concrete things that could be improved."
}}"""

    print("Sending to Claude...")
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text
    result = json.loads(raw)
    result["repo_name"] = f"{repo_data['owner']}/{repo_data['repo']}"
    return result