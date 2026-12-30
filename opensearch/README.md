# OpenSearch UEBA

Nguồn thực tế là index cảnh báo Wazuh có dữ liệu xác thực, thường dùng `wazuh-alerts-*`. Demo chạy riêng trên `ueba-ssh-demo` và dùng dữ liệu giả lập trong file Dev Tools đi kèm.

| Mục | Demo lịch sử |
|---|---|
| Index | `ueba-ssh-demo` |
| Timestamp | `timestamp` |
| Đối tượng | `data.dstuser` |
| Feature | `value_count` trên `timestamp` |
| Khoảng phân tích | Từ 05/12/2026 00:00 đến 12/12/2026 00:00 UTC+7 |
| Cửa sổ của ca đã quan sát | 10 phút |
| Dấu hiệu demo | `demo-user-a` tăng tới 8 lượt so với kỳ vọng khoảng 1 lượt |

Detector SSH thật dùng bộ lọc tương ứng với đăng nhập thành công hoặc thất bại. Kiểm tra trường thực tế trong Discover trước khi thêm detector. Với SSH, tên tài khoản nằm ở `data.dstuser`, IP nguồn có thể ở `data.srcip`. Khi làm detector mới cho VPN, Windows hoặc mạng, chọn trường theo nguồn log đó.

OpenSearch Alerting đọc kết quả detector. Monitor môi trường kiểm thử SSH thất bại từng dùng `anomaly_grade > 0.7` và `confidence > 0.3`. Khi khớp, action gửi HTTP POST vào Jira Automation với detector, entity, grade, confidence và cửa sổ dữ liệu. Các ngưỡng này là cấu hình của ca minh họa.

[Cấu hình chi tiết ca SSH thất bại và kiểm thử webhook](ssh-failure-ueba.md).

## Hai detector SSH trong môi trường kiểm thử

| Detector | Nhóm log | Khoảng phân tích | Feature |
|---|---|---|---|
| [SSH đăng nhập thành công](ssh-success-detector.sanitized.json) | `authentication_success` | 10 phút | `login_count` |
| [SSH đăng nhập thất bại](ssh-failure-detector.sanitized.json) | `authentication_failed` | 5 phút | `failed_login_count` |

Cả hai detector phân nhóm theo `data.dstuser`, dùng `timestamp` và chờ 1 phút để log vào Indexer. Bản JSON giữ cấu hình detector đã đọc từ môi trường đã triển khai và bỏ metadata hệ thống, tài khoản và quyền. Chưa thử tạo detector mới từ các file này.

## Hai monitor và payload Jira

| Monitor | Lịch và cửa sổ kết quả | Trigger | Số lượt trong payload |
|---|---|---|---|
| [UEBA SSH Login](ssh-success-monitor.sanitized.json) | 20 phút | Grade > 0.7 và confidence > 0.3 | `login_count` |
| [UEBA SSH Failure](ssh-failure-monitor.sanitized.json) | 10 phút | Grade > 0.7 và confidence > 0.3 | `failed_login_count` |

Cả hai monitor lấy kết quả từ `.opendistro-anomaly-results*`, lọc theo detector và sắp theo grade rồi confidence giảm dần. Trong môi trường kiểm thử, hai action dùng chung một channel Jira và đều tắt throttle. Các bản JSON trong repo để monitor ở trạng thái tắt và thay ID detector, ID channel bằng giá trị mẫu. Cần cấu hình theo môi trường đích trước khi chạy.

Payload nhánh thành công có [mẫu Mustache](ssh-success-jira-message.example.json) và [mẫu JSON giả lập](../samples/opensearch-to-jira-ssh-success.json). Hai nhánh Jira dùng cùng [payload gửi Shuffle](../jira/ueba-to-shuffle.json).
