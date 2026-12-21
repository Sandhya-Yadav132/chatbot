import os
import sys
import json
import subprocess
import urllib.request
import urllib.error

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
REPO = os.environ["GITHUB_REPOSITORY"]
PR_NUMBER = os.environ["PR_NUMBER"]
BASE_SHA = os.environ["BASE_SHA"]
HEAD_SHA = os.environ["HEAD_SHA"]

# 1. Get the git diff (skip lockfiles, build outputs, and binary assets)
diff_cmd = [
    "git", "diff", f"{BASE_SHA}...{HEAD_SHA}",
    "--", ".",
    ":!*.lock", ":!package-lock.json", ":!yarn.lock",
    ":!*.png", ":!*.jpg", ":!*.svg", ":!*.pdf"
]
diff_output = subprocess.check_output(diff_cmd, text=True)

if not diff_output.strip():
    print("No relevant code changes found. Skipping review.")
    sys.exit(0)

# Keep diff within safe size limits for free-tier token quotas
diff_output = diff_output[:30000]

# 2. Ask Gemini for severity-tagged JSON feedback
prompt = f"""You are a senior software engineer reviewing a GitHub Pull Request.
Analyze the git diff below and return ONLY valid JSON matching this exact structure:
{{
  "summary": "Brief 2-3 sentence overall review.",
  "comments": [
    {{
      "path": "exact/file/path.py",
      "line": 42,
      "severity": "critical",
      "body": "Concise, actionable suggestion or bug explanation."
    }}
  ]
}}

Severity rules (be strict—avoid false positives):
- "critical": ONLY for definite bugs, crashes, broken logic, security vulnerabilities, or leaked secrets/API keys.
- "warning": Potential edge cases, performance issues, or risky patterns that do NOT warrant blocking a merge.
- "info": Minor readability or maintainability suggestions.

Additional rules:
- Only comment on added or modified lines (lines starting with '+' in the diff).
- Skip trivial formatting or style nitpicks.
- If there are no issues, return an empty list for "comments".

Git Diff:
```diff
{diff_output}
```"""

gemini_url = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
)

payload = json.dumps({
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {"responseMimeType": "application/json"}
}).encode("utf-8")

req = urllib.request.Request(
    gemini_url,
    data=payload,
    headers={"Content-Type": "application/json"},
    method="POST"
)

with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read().decode("utf-8"))
    raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
    review_data = json.loads(raw_text)

# 3. Classify comments and determine whether to block
raw_comments = review_data.get("comments", [])
critical_issues = [c for c in raw_comments if c.get("severity") == "critical"]
has_critical = len(critical_issues) > 0

severity_badges = {
    "critical": "🔴 **[CRITICAL]**",
    "warning": "🟡 **[WARNING]**",
    "info": "🔵 **[INFO]**",
}

inline_comments = [
    {
        "path": c["path"],
        "line": int(c["line"]),
        "side": "RIGHT",
        "body": f"{severity_badges.get(c.get('severity'), '🔵 **[INFO]**')} {c['body']}"
    }
    for c in raw_comments
    if c.get("path") and c.get("line") and c.get("body")
]

review_event = "REQUEST_CHANGES" if has_critical else "COMMENT"
status_banner = (
    f"**Status:** ❌ Blocked — {len(critical_issues)} critical issue(s) found."
    if has_critical
    else "**Status:** ✅ Passed — no critical issues found."
)

review_body = (
    f"### 🤖 Custom AI PR Review\n\n"
    f"{status_banner}\n\n"
    f"{review_data.get('summary', 'Review completed.')}"
)

# 4. Post the review to GitHub PR Reviews API
review_url = f"https://api.github.com/repos/{REPO}/pulls/{PR_NUMBER}/reviews"
review_payload = json.dumps({
    "commit_id": HEAD_SHA,
    "event": review_event,
    "body": review_body,
    "comments": inline_comments
}).encode("utf-8")

headers = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "Content-Type": "application/json",
}

try:
    review_req = urllib.request.Request(review_url, data=review_payload, headers=headers, method="POST")
    with urllib.request.urlopen(review_req) as resp:
        print(f"Posted {review_event} with {len(inline_comments)} inline comment(s). Status: {resp.status}")
except urllib.error.HTTPError as e:
    # Fallback if an inline line number isn't inside a diff hunk
    print(f"Inline review failed ({e.code}): {e.read().decode()}. Falling back to summary comment.")
    fallback_body = f"{review_body}\n\n"
    for c in inline_comments:
        fallback_body += f"- **`{c['path']}:{c['line']}`**: {c['body']}\n"
    fallback_url = f"https://api.github.com/repos/{REPO}/issues/{PR_NUMBER}/comments"
    fb_req = urllib.request.Request(
        fallback_url,
        data=json.dumps({"body": fallback_body}).encode("utf-8"),
        headers=headers,
        method="POST"
    )
    with urllib.request.urlopen(fb_req) as resp:
        print(f"Posted fallback summary comment. Status: {resp.status}")

# 5. Fail the GitHub Actions check ONLY for critical issues
if has_critical:
    print(f"Failing check due to {len(critical_issues)} critical issue(s).")
    sys.exit(1)

print("No critical issues found. Check passed.")
sys.exit(0)