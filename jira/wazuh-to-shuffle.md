# MSS - Forward Wazuh Incidents to Shuffle

Sau khi [custom-jira](../wazuh/custom-jira) tạo ticket từ alert Wazuh, flow này chuyển mã ticket đủ điều kiện sang [Shuffle Workflow 01](../shuffle/01.md).

| Bước | Cấu hình đã xác nhận |
|---|---|
| Work item created | Điều kiện ngay trong trigger kiểm tra summary có `[Rule 100100]`, `[Rule 100120]` hoặc `[Rule 5715]` |
| JQL condition | `project = MSS AND issuetype = 10003` |
| Edit request type | `Report a system problem` |
| Send web request | POST JSON với body `{"issue":{"key":"{{issue.key}}"}}` |

Danh sách Rule ID ở trigger Jira và bộ lọc integration trên Wazuh được cấu hình riêng.

Audit log của ca VPN rule 100120 ghi nhận cả bốn bước thành công và Jira báo đã gửi web request. Shuffle 01 dùng mã trong body để đọc lại ticket từ Jira.

[JSON đã lọc](wazuh-to-shuffle.sanitized.json) dùng để tham chiếu khi dựng lại flow. Gán phạm vi Jira và webhook trong môi trường của bạn. Chưa thử import bản đã lọc.
