# Jira Automation · Tạo UEBA Incident

**MSS - Create UEBA Incident** nhận HTTP POST từ channel OpenSearch. Hai nhánh trong môi trường kiểm thử chọn theo giá trị `{{webhookData.detector}}`.

| Detector | Nhánh ticket |
|---|---|
| `UEBA-SSH_Login_Activity_Anomaly` | SSH đăng nhập thành công bất thường |
| `User_Authentication_Failure_Anomaly` | SSH đăng nhập thất bại bất thường |

Trong từng nhánh, dùng **Create work item** với dự án MSS và loại **[System] Incident**. Điền tài khoản, grade, confidence, số lượt và thời điểm detector vào nội dung ticket. Với nhánh thất bại, trường số lượt là `{{webhookData.failed_login_count}}`.

Sau **Create work item**, chọn **Branch → Most recently created work item**, rồi **Edit request type → Report a system problem**. Thêm **Send web request**, phương thức POST, header `Content-Type: application/json` và body **Custom data**. Đặt URL từ webhook mới của [Workflow 01](../shuffle/01.md).

Payload dưới đây lấy từ cấu hình **Send web request** của cả hai nhánh SSH. Hai trường thời gian khớp với [Message OpenSearch](../opensearch/ssh-failure-jira-message.example.json) và tham số của cả hai node tra IP trong Workflow 01. Jira lấy mã Incident từ ticket vừa tạo trong nhánh. [JSON của bước gửi webhook](ueba-to-shuffle.json).

```json
{
  "issue": {"key":"{{issue.key}}"},
  "detector":"{{webhookData.detector}}",
  "entity":"{{webhookData.entity}}",
  "window_start":"{{webhookData.window_start}}",
  "window_end":"{{webhookData.window_end}}"
}
```

Sau một lần thử, đối chiếu mã ticket trong **Audit log**, dữ liệu `$exec` trong **Shuffle Debug** và Source IP hoặc bằng chứng trên Jira. Đã đối chiếu payload của cả hai nhánh. Workflow 01 dùng tên detector để chọn nhóm log `authentication_success` hoặc `authentication_failed`. Cây cấu hình từ [export Jira đã lọc](create-ueba-incident.sanitized.json) giữ đủ 14 thành phần, gồm trigger và hai nhánh. Bản JSON dùng để tham chiếu khi dựng lại flow. Điền project, loại ticket, request type và webhook theo site đích trong Jira. Tạo secret mới cho Incoming webhook và đặt trong channel OpenSearch. Cấu trúc JSON này đã bỏ metadata tenant và chưa được thử import.

Trong cả hai nhánh, **Create work item** đặt Response Action là `Monitor Only`, SOAR Status là `Pending` và Action Status là `Not Started`. Nhánh thất bại thêm label `ueba`.
