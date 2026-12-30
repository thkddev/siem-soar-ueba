# Find UEBA Source IP · Hai nhánh của 01

[Sơ đồ đầy đủ và điều kiện từng dây](workflows/lookup.md) · [JSON đã lọc](workflows/lookup.json)

[01](01.md) truyền mã Jira, tài khoản và khoảng thời gian của anomaly. Bảng này tách hai lần gọi. Cả hai lần gọi cùng trỏ tới Find UEBA Source IP.

| Node gọi | Giá trị detector | auth_group | Sau khi tra |
|---|---|---|---|
| Run UEBA Source IP Lookup | `UEBA-SSH_Login_Activity_Anomaly` | `authentication_success` | Run Login Activity Incident Enrichment |
| Run UEBA Failure Source IP Lookup | `User_Authentication_Failure_Anomaly` | `authentication_failed` | Run Failure Incident Enrichment |

```json
{"issue":{"key":"$http_1.body.key"},"entity":"$exec.entity","window_start":"$exec.window_start","window_end":"$exec.window_end","auth_group":"authentication_success"}
```

Nhánh thất bại thay giá trị cuối bằng `authentication_failed`. Xác nhận tên nhóm trong log thực tế. Thời gian dùng epoch mili giây.

```mermaid
flowchart TD
 A[Find UEBA Source IP] -->|Một nguồn xác định| B[Update Jira Source IP]
 A -->|Có log mẫu| C[Build Jira Evidence]
 C -->|Tạo payload thành công| D[Update Jira Sample Raw Log]
 A -->|Không có log| X[Dừng và kiểm tra bộ lọc]
 B -->|204| Y[Kiểm tra IP trên Jira]
 D -->|204| Z[Kiểm tra năm trường trên Jira]
```

## Truy vấn và ghi dữ liệu

**Find UEBA Source IP** dùng POST `/wazuh-alerts-*/_search` qua runtime nội bộ. Bản xuất chọn log sớm nhất trong khung giờ, chỉ lấy SSH trên agent 000 và tổng hợp tối đa 10 IP.

```json
{
"size": 1,
"sort": [{"timestamp": {"order": "asc"}}],
  "track_total_hits": true,
  "query": {
    "bool": {
      "filter": [
        { "term": { "agent.id": "000" } },
        { "term": { "rule.groups": "sshd" } },
        { "term": { "rule.groups": "$exec.auth_group" } },
        { "term": { "data.dstuser": "$exec.entity" } },
        {
          "range": {
            "timestamp": {
              "gte": "$exec.window_start",
              "lt": "$exec.window_end",
              "format": "epoch_millis"
            }
          }
        }
      ]
    }
  },
  "aggs": {
    "source_ips": {
      "terms": { "field": "data.srcip", "size": 10 }
    }
  }
}
```

- **Update Jira Source IP** dùng PUT `/rest/api/3/issue/$exec.issue.key`. Đề xuất chỉ ghi `customfield_10060` khi HTTP 200, không timeout, không lỗi shard, có đúng một bucket bao phủ toàn bộ hit và IP mẫu khớp. Lấy IP từ `body.aggregations.source_ips.buckets[0].key`. Nhiều IP thì giữ nguyên trường và chuyển rà soát.
- **Build Jira Evidence** lấy `body.hits.hits[0]._source`. [Mã từ bản xuất](Build_Jira_Evidence.py) bổ sung ba trường metadata nếu có dữ liệu và tạo Sample Raw Log từ `full_log`, Raw Wazuh Alert từ toàn bộ bản ghi dưới dạng khối JSON, Agent Name từ `agent.name`, Rule Name từ `rule.description` và Alert ID từ `id`. Một log mẫu chỉ đại diện cho một sự kiện.
- **Update Jira Sample Raw Log** gọi PUT cùng URL với body là đối tượng `$build_jira_evidence.message`. Hai PUT chạy trên hai nhánh riêng. Đọc lại Jira để xác minh từng nhánh trước khi kết luận.

Ca thành công đã đọc lại đủ năm trường. Nhánh thất bại đã ghi IP và gọi 02. Cần xác minh lại năm trường của nhánh thất bại. Nếu `hits.total.value` dương nhưng `hits.hits` rỗng, kiểm tra `size` trước khi đọc log mẫu.
