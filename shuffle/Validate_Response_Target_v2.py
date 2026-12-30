# Shuffle Tools / Execute Python - chỉ kiểm tra, không gọi firewall.
import ipaddress
import json
import re

results = self.full_execution.get("results", [])

def parse(value):
    return json.loads(value) if isinstance(value, str) else value

def normalize_ip(value):
    if value is None or (isinstance(value, str) and value.strip() in ("", "-")):
        return None
    if not isinstance(value, str) or "%" in value:
        raise ValueError("Cần một địa chỉ IP đơn")
    addr = ipaddress.ip_address(value.strip())
    if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:
        addr = addr.ipv4_mapped
    return str(addr)

def read_result(name, records):
    matches = []
    for record in records:
        label = record.get("action", {}).get("label") or ""
        if re.sub("[^a-z0-9]", "", label.lower()) == name:
            matches.append(record)
    if len(matches) != 1:
        raise ValueError("Thiếu hoặc trùng kết quả node " + name)
    result = parse(matches[0]["result"])
    if result.get("success") is not True:
        raise ValueError("Node chưa thành công: " + name)
    return result

jira = read_result("readjiraticket", results)
if jira.get("status") != 200:
    raise ValueError("Không đọc được ticket Jira")
issue = parse(jira["body"])
key = issue["key"]
fields = issue["fields"]
approval = parse(read_result("checklatestapproval", results)["message"])
ip_check = parse(read_result("validatesourceip", results)["message"])
ip = ip_check.get("source_ip")
agent = fields.get("customfield_10094")
alert_id = fields.get("customfield_10097")

out = {
    "issue_key": key, "agent_name": agent, "agent_id": None,
    "alert_id": alert_id, "source_ip": ip,
    "approval_id": approval.get("approval_id"),
    "evidence_match": False, "target_match": False,
    "mode": "dry_run", "execute_response": False
}

# Chỉ đối chiếu log mẫu. Máy ghi log có thể khác máy cần xử lý.
try:
    if not key or key != approval.get("issue_key") or key != ip_check.get("issue_key"):
        raise ValueError("Mã ticket không khớp")
    if approval.get("approval_match") is not True or not out["approval_id"]:
        raise ValueError("Chưa xác minh lần duyệt")
    if ip_check.get("validation_passed") is not True or normalize_ip(fields.get("customfield_10060")) != ip:
        raise ValueError("IP chưa được xác minh")
    blocks = fields["customfield_10099"]["content"]
    if len(blocks) != 1 or blocks[0]["type"] != "codeBlock":
        raise ValueError("Cần đúng một bản ghi JSON")
    raw = json.loads("".join(part["text"] for part in blocks[0]["content"]))
    agent_id = raw["agent"]["id"]
    out["agent_id"] = agent_id
    if not isinstance(agent_id, str) or not agent_id.strip() or not agent or agent != raw["agent"]["name"]:
        raise ValueError("Agent ID thiếu hoặc Agent Name không khớp")
    if not raw.get("id") or (alert_id and raw["id"] != alert_id):
        raise ValueError("Alert ID thiếu trong log hoặc không khớp")
    out["alert_id"] = raw["id"]
    rule_description = fields.get("customfield_10096")
    if rule_description and raw["rule"]["description"] != rule_description:
        raise ValueError("Mô tả rule không khớp")
    data = raw["data"]
    win_ip = ((data.get("win") or {}).get("eventdata") or {}).get("ipAddress")
    sources = {normalize_ip(v) for v in (data.get("srcip"), data.get("src_ip"), win_ip)}
    sources.discard(None)
    if sources != ({ip} if ip is not None else set()):
        raise ValueError("IP nguồn trong log và trong ticket không khớp")
    out["evidence_match"] = True
    out["reason"] = "Khớp log mẫu. Chưa có đích phản ứng được duyệt riêng."
except (KeyError, IndexError, AttributeError, TypeError, json.JSONDecodeError):
    out["reason"] = "Thiếu trường hoặc Raw Wazuh Alert không đúng cấu trúc"
except ValueError as err:
    out["reason"] = str(err)

print(json.dumps(out, ensure_ascii=False))
