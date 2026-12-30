# MSS - Approval Decision

Jira gửi kết quả sau khi hoàn tất phê duyệt tới webhook riêng của [Shuffle Workflow 03](../shuffle/03.md).

1. **Approval completed** nhận sự kiện trong phạm vi đã chọn ở Jira.
2. **Log action** ghi mã ticket và quyết định vào Audit log.
3. **Send web request** gửi POST với Content-Type application/json và body Custom data. Cấu hình URL webhook thật trong Jira tại môi trường đích.

[JSON đã lọc](approval-decision.sanitized.json) giữ ba thành phần của flow. URL webhook và thông tin định danh site đã được thay bằng giá trị mẫu. Tệp dùng để tham chiếu khi dựng lại flow.

Body gửi mã ticket, quyết định và thời điểm hoàn tất theo mẫu `yyyy-MM-dd'T'HH:mm:ss.SSSZ`. [Payload giả lập](../samples/jira-approval-webhook.json) dùng cùng định dạng. Workflow 03 đọc lại approval trên Jira để đối chiếu quyết định và thời gian trước khi xử lý tiếp. Cấu hình được kiểm tra ngoại tuyến bằng cách thay smart values bằng dữ liệu mẫu rồi so với định dạng Python của Workflow 03.
