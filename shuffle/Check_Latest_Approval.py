import json
from datetime import datetime

def parse(value):
    if isinstance(value, str):
        return json.loads(value)
    return value

# Doc du lieu webhook
payload = parse(self.full_execution.get("execution_argument"))

key = payload["issue"]["key"]
stamp = payload["approval_completed"]

dt = datetime.strptime(
    stamp,
    "%Y-%m-%dT%H:%M:%S.%f%z"
)

webhook_ms = round(dt.timestamp() * 1000)

# Doc ket qua Verify Jira Approval
matches = []

for r in self.full_execution["results"]:
    label = r.get("action", {}).get("label", "")

    if label.lower().replace("_", " ").strip() == "verify jira approval":
        matches.append(parse(r["result"]))

if len(matches) != 1 or matches[0].get("status") != 200:
    raise ValueError("Kiem tra node Verify Jira Approval")

body = parse(matches[0]["body"])
rows = body.get("values", [])

if body.get("start") != 0 or body.get("isLastPage") is not True:
    raise ValueError("Chua lay du cac trang")

if not rows or len(rows) != body.get("size"):
    raise ValueError("Danh sach approval trong hoac thieu")

# Tim approval moi nhat
times = []

for row in rows:
    times.append(int(row["createdDate"]["epochMillis"]))

newest = max(times)

if times.count(newest) != 1:
    raise ValueError("Co nhieu approval cung thoi diem moi nhat")

latest = rows[times.index(newest)]

# Kiem tra quyet dinh
decision = str(
    latest.get("finalDecision") or "unknown"
).lower()

done = (latest.get("completedDate") or {}).get("epochMillis")

# Kiem tra dung ticket
url = body.get("_links", {}).get("self", "").split("?")[0]

ticket_match = bool(key) and url.rstrip("/").endswith(
    "/request/" + key + "/approval"
)

# Doi chieu thoi gian va quyet dinh
time_match = done is not None and webhook_ms == int(done)

decision_match = (
    str(payload.get("decision", "")).lower() == decision
)

approved = decision == "approved" and done is not None

approval_match = (
    approved
    and ticket_match
    and time_match
    and decision_match
)

# Tra ket qua
print(json.dumps({
    "issue_key": key,
    "approval_id": latest["id"],
    "decision": decision,
    "latest_approved": approved,
    "webhook_ms": webhook_ms,
    "jira_completed_ms": done,
    "ticket_match": ticket_match,
    "time_match": time_match,
    "decision_match": decision_match,
    "approval_match": approval_match
}))
