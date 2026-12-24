import json, os, urllib.parse, urllib.request

ROLE = "Data analyst", "Data scientist"
CITY = "Chennai"
SKILLS = ["python", "sql", "excel", "Tableau"]


params = urllib.parse.urlencode({
    "app_id": os.environ["ADZUNA_APP_ID"],
    "app_key": os.environ["ADZUNA_APP_KEY"],
    "what": ROLE,
    "where": CITY,
    "max_days_old": 3,
    "sort_by": "date",
    "results_per_page": 50,
})
url = "https://api.adzuna.com/v1/api/jobs/in/search/1?" + params
with urllib.request.urlopen(url, timeout=30) as r:
    jobs = json.load(r)["results"]

try:
    with open("seen.txt") as f:
        seen = set(f.read().split())
except FileNotFoundError:
    seen = set()

new = [j for j in jobs if str(j["id"]) not in seen]
if not new:
    print("No new jobs")
    raise SystemExit

lines = ["@" + os.environ["GITHUB_REPOSITORY_OWNER"], ""]
for j in new:
    text = (j["title"] + " " + j.get("description", "")).lower()
    matched = [s for s in SKILLS if s.lower() in text]
    company = j.get("company", {}).get("display_name", "Unknown")
    lines.append(f"- **{j['title']}** | {company} | [Apply]({j['redirect_url']})"
                 + (f" | skills: {', '.join(matched)}" if matched else ""))

req = urllib.request.Request(
    f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/issues",
    data=json.dumps({"title": f"{len(new)} new {ROLE} jobs",
                     "body": "\n".join(lines)}).encode(),
    headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
             "Accept": "application/vnd.github+json"},
)
urllib.request.urlopen(req, timeout=30)

with open("seen.txt", "a") as f:
    f.writelines(f"{j['id']}\n" for j in new)
