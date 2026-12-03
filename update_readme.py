"""Rewrite the RECENT_PRS block in README.md with your latest open/merged PRs to selected orgs.

Runs in GitHub Actions with the default GITHUB_TOKEN. Standard library only.
"""
import json
import os
import re
import urllib.parse
import urllib.request

USER = "PrageethBanuka"
LIMIT = 5
README = "README.md"
ORGS = ["openchoreo", "wso2"]  # Choreo Labs (formerly WSO2) GitHub orgs; add more as you contribute

query = f"author:{USER} is:pr " + " ".join(f"org:{o}" for o in ORGS)
url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
    {"q": query, "sort": "updated", "order": "desc", "per_page": 30}
)
req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
if token := os.environ.get("GITHUB_TOKEN"):
    req.add_header("Authorization", f"Bearer {token}")

with urllib.request.urlopen(req) as resp:
    items = json.load(resp)["items"]

lines = []
for pr in items:
    merged_at = pr.get("pull_request", {}).get("merged_at")
    if pr["state"] == "closed" and not merged_at:
        continue  # skip abandoned PRs
    repo = pr["repository_url"].split("/repos/")[1]
    status = f"merged {merged_at[:10]}" if merged_at else "in review"
    title = pr["title"].replace("|", "\\|")
    lines.append(f"- [{title}]({pr['html_url']}) · `{repo}` · {status}")
    if len(lines) == LIMIT:
        break

body = "\n".join(lines) or "_Nothing merged yet._"
block = f"<!-- RECENT_PRS:START -->\n{body}\n<!-- RECENT_PRS:END -->"

with open(README, encoding="utf-8") as f:
    text = f.read()
text = re.sub(r"<!-- RECENT_PRS:START -->.*?<!-- RECENT_PRS:END -->", lambda _: block, text, flags=re.S)
with open(README, "w", encoding="utf-8") as f:
    f.write(text)
