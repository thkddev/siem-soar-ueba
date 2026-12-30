# Kết quả kiểm thử

| Ca thử | Kết quả đã ghi nhận |
|---|---|
| VPN rule `100120` | Tạo ticket Jira từ Wazuh và tự điền đủ bốn trường phản ứng. |
| SSH UEBA giả lập | Phát hiện một cửa sổ của tài khoản mẫu có 8 lượt, so với kỳ vọng khoảng 1. |
| Làm giàu ticket SSH | Jira chấp nhận PUT cập nhật log và metadata với HTTP 204. |
| Workflow 03 Monitor Only | Jira chấp nhận cập nhật SOAR Status với HTTP 204, sau đó giao diện Jira hiển thị Manual Review. |
| Workflow 03 với ticket VPN | Xác nhận đúng lần duyệt và đối chiếu IP, bằng chứng sau khi bỏ giới hạn một IP cố định. |
| Windows Active Response | Thấy firewall của Windows Agent tạo rule chặn IP thử nghiệm. Ca này chạy riêng với Workflow 03. |

Thêm ảnh đã rà soát vào thư mục này nếu cần trình bày bằng chứng trên GitHub. Bảng trên ghi kết quả từ tài liệu và nhật ký triển khai.
