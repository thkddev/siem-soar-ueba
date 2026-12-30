# Tệp đã gom và cấu hình cần export

| Hạng mục | Có trong repo | Cần lấy thêm từ môi trường đã triển khai |
|---|---|---|
| Wazuh | Mẫu log VPN, cấu hình thu log, [rule VPN 100120](../wazuh/vpn_rules.xml), [rule kiểm thử Windows 100100](../wazuh/windows-jira-event-rule.xml) và [bộ lọc integration trên Manager](../wazuh/custom-jira.integration.excerpt.xml), [script custom-jira](../wazuh/custom-jira) | Các rule còn lại |
| OpenSearch | 4.385 sự kiện SSH giả lập, hai detector SSH đã lọc cho [thành công](../opensearch/ssh-success-detector.sanitized.json) và [thất bại](../opensearch/ssh-failure-detector.sanitized.json) và hai monitor SSH đã lọc cho [thành công](../opensearch/ssh-success-monitor.sanitized.json) và [thất bại](../opensearch/ssh-failure-monitor.sanitized.json) | Thông số channel có thể công khai đã rà URL, header, token, ID môi trường |
| Jira | Bảng trường, payload mẫu và [cấu hình flow tạo UEBA Incident](../jira/create-ueba-incident.sanitized.json), [flow gửi quyết định phê duyệt](../jira/approval-decision.sanitized.json), [hai flow đặt giá trị phản ứng](../jira/response-defaults.md), [flow chuyển ticket Wazuh](../jira/wazuh-to-shuffle.sanitized.json) | Export các flow Jira còn lại, sơ đồ approval và screen của site |
| Shuffle | [Sáu JSON, sơ đồ từng dây](../shuffle/workflows/README.md) và sáu node Python | Gán lại kết nối, URL, runtime và kiểm thử import |
| Bằng chứng | Bảng kết quả, tiêu chí kiểm tra | Ảnh đã che hostname, user, IP, URL webhook, token, ID thực thi, mã ticket nếu cần |

Các tài liệu Word gốc và nhật ký làm việc tại máy đã được dùng để tổng hợp README và hướng dẫn. Giữ bản gốc trong workspace riêng. Các file mẫu ở repo chỉ chứa dữ liệu cần thiết để minh họa.

Trước khi publish, kiểm tra diff đã stage và rà cả ảnh, JSON export, lịch sử Git. Nếu thông tin xác thực từng lộ trong ảnh hoặc tài liệu cũ, thu hồi và thay mới tại dịch vụ phát hành.

