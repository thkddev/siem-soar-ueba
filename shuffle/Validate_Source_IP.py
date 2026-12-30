"""Validate a single source IP for evidence review in Shuffle Workflow 03."""
import ipaddress
import json
import re

matches = [
    row for row in self.full_execution.get("results", [])
    if re.sub(r"[^a-z0-9]", "", (row.get("action", {}).get("label") or "").lower())
    == "readjiraticket"
]
if len(matches) != 1:
    raise ValueError("Cần đúng một kết quả Read Jira Ticket")

response = matches[0]["result"]
if isinstance(response, str):
    response = json.loads(response)
if response.get("status") != 200:
    raise ValueError("Không đọc được ticket Jira")
issue = response["body"]
if isinstance(issue, str):
    issue = json.loads(issue)
fields = issue["fields"]
value = fields.get("customfield_10060")
option = fields.get("customfield_10134")
action = option.get("value") if isinstance(option, dict) else None
out = {
    "issue_key": issue["key"],
    "source_ip": None,
    "ip_version": None,
    "validation_passed": False,
    "ip_status": "invalid",
}

if value is None or (isinstance(value, str) and value.strip() in ("", "-")):
    out["ip_status"] = "missing"
    out["validation_passed"] = action == "Monitor Only"
    out["reason"] = "Không có IP nguồn trong trường Jira"
else:
    try:
        if not isinstance(value, str) or "%" in value:
            raise ValueError("Cần một địa chỉ IP đơn")
        addr = ipaddress.ip_address(value.strip())
        if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:
            addr = addr.ipv4_mapped
        out.update(
            source_ip=str(addr), ip_version=addr.version, ip_status="valid",
            validation_passed=True, reason="Địa chỉ hợp lệ để đối chiếu bằng chứng",
        )
    except ValueError:
        out["reason"] = "Source IP phải là một địa chỉ IPv4 hoặc IPv6 hợp lệ"

print(json.dumps(out, ensure_ascii=False))
