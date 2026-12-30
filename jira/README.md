# Jira Service Management

## Các flow chính

| Flow | Trigger và chức năng |
|---|---|
| Tạo UEBA Incident | Incoming webhook từ OpenSearch. Phân loại theo tên detector, tạo Incident rồi gửi webhook cho Shuffle. |
| [Chuyển cảnh báo Wazuh](wazuh-to-shuffle.md) | Khi tạo ticket, Automation lọc theo Rule ID trong summary, dự án và loại ticket. Sau đó chỉnh Request Type và gửi mã ticket sang Shuffle. |
| [Đặt giá trị phản ứng mặc định](response-defaults.md) | Khi tạo Incident, đặt Monitor Only nếu trường trống. Điền đích từ Agent Name nếu đã có và đích còn trống. |
| [Điền Response Target](response-defaults.md) | Khi Agent Name hoặc Response Action thay đổi, đọc lại ticket. Chỉ điền khi hành động là Monitor Only và chưa có đích. |
| [Gửi quyết định phê duyệt](approval-decision.md) | Trigger Approval completed gửi mã ticket, quyết định và thời điểm hoàn tất sang Workflow 03. |

## Trường Jira

Các ID bên dưới là ví dụ từ môi trường đã triển khai. Dùng metadata Jira của site đích để lấy ID đúng.

| Trường | ID mẫu |
|---|---|
| Source IP | `customfield_10060` |
| Username | `customfield_10093` |
| Agent Name | `customfield_10094` |
| Rule Name | `customfield_10096` |
| Alert ID | `customfield_10097` |
| Raw Wazuh Alert | `customfield_10099` |
| Sample Raw Log | `customfield_10100` |
| Response Action | `customfield_10134` |
| Response Target | `customfield_10135` |
| Action Status | `customfield_10136` |
| SOAR Status | `customfield_10137` |

Workflow 03 dùng Jira Service Management API đọc lịch sử approval và Jira REST API đọc ticket, metadata, cập nhật trạng thái. Ca Manual Review dùng `{"value":"Manual Review"}` cho trường SOAR Status.

[Chi tiết rule tạo UEBA Incident và payload gửi Workflow 01](ueba-incident.md).
