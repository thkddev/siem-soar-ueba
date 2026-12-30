# Find UEBA Source IP

[JSON](lookup.json) · [Giải thích](../lookup.md) · [Cài đặt](README.md)

Action bắt đầu là `Find_UEBA_Source_IP`. Mã E trên sơ đồ khớp bảng điều kiện bên dưới. Màu xám chỉ node không có đường vào từ điểm bắt đầu.

```mermaid
flowchart TD
 N1["Change Me"]
 style N1 fill:#dedede,color:#333
 N2["Find_UEBA_Source_IP"]
 N3["Update_Jira_Source_IP"]
 N4["Update_Jira_Sample_Raw_Log"]
 N5["Build_Jira_Evidence"]
 N2 -->|E1| N3
 N2 -->|E2| N5
 N5 -->|E3| N4
```

## Đường nối theo bản xuất

| Mã | Từ | Đến | Điều kiện trên dây |
|---|---|---|---|
| E1 | Find_UEBA_Source_IP | Update_Jira_Source_IP | `$find_ueba_source_ip.status equals 200`<br>`$find_ueba_source_ip.body.hits.total.value larger than 0`<br>`$find_ueba_source_ip.body.aggregations.source_ips.buckets.#0.doc_count equals $find_ueba_source_ip.body.hits.total.value`<br>`$find_ueba_source_ip.body.aggregations.source_ips.sum_other_doc_count equals 0` |
| E2 | Find_UEBA_Source_IP | Build_Jira_Evidence | `$find_ueba_source_ip.status equals 200`<br>`$find_ueba_source_ip.body.hits.total.value larger than 0` |
| E3 | Build_Jira_Evidence | Update_Jira_Sample_Raw_Log | `$build_jira_evidence.success equals true` |

## Cấu hình node

| Node | App | Thao tác | Ghi chú |
|---|---|---|---|
| Change Me | Shuffle Tools 1.2.0 | repeat_back_to_me | Ngoài luồng chính |
| Find_UEBA_Source_IP | http 1.4.0 | POST |  |
| Update_Jira_Source_IP | http 1.4.0 | PUT |  |
| Update_Jira_Sample_Raw_Log | http 1.4.0 | PUT |  |
| Build_Jira_Evidence | Shuffle Tools 1.2.0 | execute_python | [Python](../Build_Jira_Evidence.py) |
