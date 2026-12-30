# SSH thất bại · OpenSearch UEBA → Jira → Shuffle

Detector và monitor đã đối chiếu với phản hồi GET từ môi trường đã triển khai. Action OpenSearch đã gửi hai trường thời gian `window_start` và `window_end`. Payload Jira đã xác nhận chuyển nguyên hai trường này sang Shuffle 01, cùng mã ticket, detector và entity.

```mermaid
flowchart LR
 A[Log Wazuh trong Indexer] --> B[Detector theo tài khoản]
 B --> C[Kết quả anomaly]
 C --> D[Monitor và Trigger]
 D --> E[Channel webhook]
 E --> F[Jira tạo Incident]
 F --> G[Shuffle Workflow 01]
 G --> H[Tra log trong cửa sổ anomaly]
 H --> F
```

## Cấu hình detector

| Mục | Giá trị cấu hình |
|---|---|
| Tên | `User_Authentication_Failure_Anomaly` |
| Nguồn | `wazuh-alerts-*` |
| Bộ lọc | `agent.id = 000`, `rule.groups = sshd` và `rule.groups = authentication_failed` |
| Time field | `timestamp` |
| Khoảng phân tích và độ trễ | 5 phút, trễ 1 phút |
| Feature | `failed_login_count` dùng `value_count` trên `timestamp` |
| Category | `data.dstuser`, tiêu chí `any` |
| Chế độ chạy | Real-time, index kết quả mặc định |

Bản [JSON đã lọc](ssh-failure-detector.sanitized.json) giữ `shingle_size = 8`, `recency_emphasis = 2560`, `history = 40` và cả hai điều kiện tỷ lệ `LTE 0.2` trong rule `IGNORE_ANOMALY`. Các điều kiện này thuộc detector. Ngưỡng grade và confidence bên dưới thuộc monitor. File là cấu hình tham chiếu từ phản hồi GET, đã bỏ tài khoản, metadata giao diện và định danh do hệ thống cấp. Chưa thử dùng file để tạo detector mới.

Detector học số lượt thất bại theo từng tài khoản trong mỗi cửa sổ. Dữ liệu huấn luyện lấy từ Indexer. Grade phản ánh mức bất thường và confidence phản ánh độ tin cậy. Một sự kiện đăng nhập thất bại có thể tạo kết quả grade bằng 0.

## Cấu hình monitor và webhook

[Bản JSON đã lọc](ssh-failure-monitor.sanitized.json) giữ lịch chạy, truy vấn, trigger và nội dung action. Thay `REPLACE_WITH_DETECTOR_ID` và `REPLACE_WITH_CHANNEL_ID` bằng ID của môi trường đích. Bản repo đặt `enabled: false` và bỏ metadata cùng các index nội bộ do Alerting quản lý. Chưa thử tạo monitor mới từ file này.

Monitor thực tế đọc `.opendistro-anomaly-results*`, lấy hit đầu sau khi sắp xếp grade và confidence giảm dần, rồi so grade lớn nhất và confidence của hit đầu. Action trong môi trường kiểm thử không bật throttle.

1. Từ **Anomaly overview**, mở **Set up alerts**. Chọn **Per query monitor → Anomaly detector** và detector ở trên. Monitor SSH Failure trong tài liệu chạy mỗi 10 phút và lọc `execution_end_time` trong 10 phút gần nhất. Lọc theo ID detector của môi trường hiện tại. Truy vấn trả một hit để khớp payload.
2. Trong trigger **SSH Failure Anomaly Threshold**, dùng severity 3 và yêu cầu đồng thời `anomaly_grade > 0.7` và `confidence > 0.3`. Trigger lấy giá trị từ aggregation `max_anomaly_grade` và từ `confidence` của hit đầu. Ca đúng bằng ngưỡng bị loại.
3. Tạo hoặc chọn channel **Jira MSS - UEBA Webhook**. Đặt phương thức POST, `Content-Type: application/json` và cấu hình URL, thông tin xác thực của incoming webhook ngay trong môi trường của bạn.
4. Trong trigger, mở **Actions → Send UEBA Incident to Jira**. Chọn channel và dùng [mẫu Message](ssh-failure-jira-message.example.json). Mẫu lấy phần tử đầu tiên của entity và feature. Trước khi bật action, xem Preview với một kết quả thật và xác nhận đủ trường.
5. Trong [Jira Automation](../jira/ueba-incident.md), chuyển nguyên `window_start` và `window_end` vào payload Shuffle 01 khi chúng có giá trị. Dùng `data_start_time` và `data_end_time` làm ranh giới epoch mili giây. Thời điểm chạy monitor và thời điểm tạo ticket dùng cho theo dõi, còn truy vấn log dùng cửa sổ của detector.

## Xác minh từng đoạn

| Dấu hiệu | Kiểm tra |
|---|---|
| Có log, chưa có anomaly | Mở Real-time results và Feature breakdown. So khớp nhóm SSH, user, thời gian và trạng thái mô hình |
| Có anomaly, chưa có alert | So thời điểm thực thi detector với khoảng truy vấn của monitor. Xác nhận hit thuộc đúng detector và đủ hai ngưỡng |
| Có alert, Jira chưa có ticket | Mở kết quả action của alert và Jira Audit log. Dùng [JSON giả lập](../samples/opensearch-to-jira.json) để thử đường webhook trên rule kiểm thử |
| Có ticket, chưa có log hoặc IP | So mã Jira với `$exec.issue.key`, entity, detector và cửa sổ thời gian trong Shuffle 01. Kiểm tra [nhánh truy vấn log](../shuffle/lookup.md) |

môi trường kiểm thử đã ghi nhận luồng tự tạo Incident từ anomaly SSH thất bại và luồng tra IP được Jira xác nhận bằng HTTP 204. Các bước trên mô tả cấu hình và kiểm tra ca đó. Cần xác nhận cấu hình Jira Automation trước khi dùng bản JSON của repo cho môi trường khác.
