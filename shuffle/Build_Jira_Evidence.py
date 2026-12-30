import json
import re

results = self.full_execution.get("results", [])

for result in results:
    label = result.get("action", {}).get("label") or ""
    normalized_label = re.sub(r"[^a-z0-9]", "", label.lower())

    if normalized_label != "finduebasourceip":
        continue

    response = result["result"]

    if isinstance(response, str):
        response = json.loads(response)

    if response.get("status") != 200:
        raise ValueError(
            f"Truy vấn Wazuh trả HTTP {response.get('status')}"
        )

    body = response["body"]

    if isinstance(body, str):
        body = json.loads(body)

    if body.get("timed_out") or body.get("_shards", {}).get("failed", 0):
        raise ValueError("Truy vấn Wazuh trả kết quả không đầy đủ")

    hits = body["hits"]["hits"]

    if not hits:
        raise ValueError("Truy vấn Wazuh chưa trả về log mẫu")

    sample = hits[0]["_source"]

    raw_log = sample.get("full_log")

    if not raw_log:
        raise ValueError("Log mẫu thiếu full_log")

    # Sample Raw Log
    # Raw Wazuh Alert
    payload = {
        "fields": {
            "customfield_10100": raw_log,

            "customfield_10099": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "codeBlock",
                        "attrs": {
                            "language": "json"
                        },
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(
                                    sample,
                                    ensure_ascii=False,
                                    indent=2
                                )
                            }
                        ]
                    }
                ]
            }
        }
    }

    # Bổ sung Agent Name, Rule Name, Alert ID
    extra = {
        "customfield_10094": (
            sample.get("agent") or {}
        ).get("name"),

        "customfield_10096": (
            sample.get("rule") or {}
        ).get("description"),

        "customfield_10097": sample.get("id")
    }

    for key, value in extra.items():
        if value is not None and str(value).strip():
            payload["fields"][key] = str(value).strip()

    print(json.dumps(payload, ensure_ascii=False))
    break

else:
    labels = [
        result.get("action", {}).get("label")
        for result in results
    ]

    raise ValueError(
        f"Không tìm thấy node tra log. Các node: {labels}"
    )
