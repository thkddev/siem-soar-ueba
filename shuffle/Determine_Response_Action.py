# Shuffle Tools / Execute Python - chỉ kiểm tra, không gọi firewall.
import json
import re

# Điền mã của đúng một ticket kiểm thử để thử ghi SOAR Status. Để trống khi chạy thử.
JIRA_STATUS_DEMO_ISSUE = ""
JIRA_BASE_URL = "https://example.atlassian.net"

results = self.full_execution.get("results", [])

def parse(value):
    return json.loads(value) if isinstance(value, str) else value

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

def option_value(field):
    value = field.get("value") if isinstance(field, dict) else None
    return value.strip() if isinstance(value, str) else ""

jira = read_result("readjiraticket", results)
if jira.get("status") != 200:
    raise ValueError("Không đọc được ticket Jira")
issue = parse(jira["body"])
fields = issue["fields"]
requested = option_value(fields.get("customfield_10134"))
destination = fields.get("customfield_10135")
destination = destination.strip() if isinstance(destination, str) else ""
action_status = option_value(fields.get("customfield_10136"))
soar_status = option_value(fields.get("customfield_10137"))

target = parse(read_result("validateresponsetarget", results)["message"])
cache = read_result("checkexecutedapproval", results)
key = target.get("issue_key")
approval_id = target.get("approval_id")
expected = f"mss-response:{key}:{approval_id}"
out = {
    "issue_key": key, "approval_id": approval_id,
    "agent_name": target.get("agent_name"), "agent_id": target.get("agent_id"),
    "response_action": requested, "response_target": destination,
    "action_status": action_status, "soar_status": soar_status,
    "approval_bound_to_request": False,
    "preview": None,
    "mode": "dry_run", "execute_response": False,
    "action": "STOP"
}
if target.get("mode") != "dry_run" or target.get("execute_response") is not False:
    out["reason"] = "Chỉ hỗ trợ chạy thử"
elif not key or issue.get("key") != key:
    out["reason"] = "Mã ticket Jira không khớp"
elif target.get("evidence_match") is not True:
    out["reason"] = target.get("reason") or "Chưa khớp bằng chứng"
elif not key or not approval_id or cache.get("key") != expected:
    out["reason"] = "Khóa cache không khớp ticket và lần duyệt"
elif cache.get("found") is True:
    out["action"] = "SKIP_ALREADY_PROCESSED"
    out["reason"] = "Đã có khóa xử lý"
elif cache.get("found") is not False:
    out["reason"] = "Không xác định được trạng thái cache"
else:
    # Dữ liệu hiện tại trên ticket có thể đã đổi sau khi duyệt.
    # Không dùng kết quả xem trước để ghi cache hoặc thực thi.
    out["cache_status"] = "UNCONFIRMED"
    if not all((requested, destination, action_status, soar_status)):
        out["reason"] = "Thiếu dữ liệu trong bốn trường phản ứng của Jira"
    elif action_status != "Not Started" or soar_status != "Pending":
        out["reason"] = "Ca thử yêu cầu Action Status = Not Started và SOAR Status = Pending"
    elif requested == "Monitor Only":
        if destination != target.get("agent_name") or destination != fields.get("customfield_10094"):
            out["reason"] = "Đích theo dõi không khớp agent trên ticket và log mẫu"
        else:
            out["preview"] = "MONITOR_ONLY"
            out["action"] = "REVIEW_ONLY"
            out["reason"] = "Đích theo dõi khớp. Chưa xác minh cache và nội dung lúc duyệt."
    else:
        out["action"] = "REVIEW_ONLY"
        out["reason"] = "Cần SOC xem xét. Ca thử chỉ hỗ trợ Monitor Only."

# Chuẩn bị payload. Node HTTP riêng dùng write_jira để quyết định có gửi PUT.
out["jira_update_preview"] = None
out["write_jira"] = False
if out["action"] == "REVIEW_ONLY" and out["preview"] == "MONITOR_ONLY":
    try:
        meta = read_result("readjiraeditmeta", results)
        out["editmeta_status"] = meta.get("status")
        if meta.get("status") != 200:
            raise ValueError(f"Read Jira Editmeta trả HTTP {meta.get('status')}")
        expected_url = f"{JIRA_BASE_URL}/rest/api/3/issue/{key}/editmeta"
        if str(meta.get("url", "")).split("?")[0].rstrip("/") != expected_url:
            raise ValueError("URL Read Jira Editmeta thiếu hoặc không khớp ticket")
        metadata = parse(meta["body"])["fields"]
        status_field = metadata.get("customfield_10137")
        if not isinstance(status_field, dict):
            raise ValueError("Jira không liệt kê SOAR Status trong fields của editmeta")
        if "set" not in (status_field.get("operations") or []):
            raise ValueError("SOAR Status có trong editmeta nhưng thiếu thao tác set")
        candidates = []
        for opt in status_field.get("allowedValues") or []:
            if option_value(opt) == "Manual Review" and opt.get("id"):
                candidates.append(str(opt["id"]))
        if len(candidates) != 1:
            raise ValueError("Không tìm thấy đúng một lựa chọn Manual Review có ID")
        out["jira_update_preview"] = {
            "from": soar_status,
            "to": "Manual Review",
            "body": {"fields": {"customfield_10137": {"value": "Manual Review"}}}
        }
        out["write_jira"] = (
            re.fullmatch(r"[A-Z][A-Z0-9_]*-[1-9][0-9]*", JIRA_STATUS_DEMO_ISSUE) is not None
            and key == JIRA_STATUS_DEMO_ISSUE
        )
    except (TypeError, KeyError, AttributeError, json.JSONDecodeError):
        out["preview_reason"] = "Read Jira Editmeta thiếu body.fields hoặc dữ liệu JSON không hợp lệ"
    except ValueError as err:
        out["preview_reason"] = str(err)
print(json.dumps(out, ensure_ascii=False))
