# Shuffle · Từ cảnh báo tới kết quả trên Jira

Có ba điểm bắt đầu độc lập. Một ticket mới gọi 01. Quyết định duyệt gọi 03. Đồng hồ kích hoạt 04. Đọc từng sơ đồ bên dưới để theo đường đi của một ticket.

```mermaid
flowchart LR
 A[Jira tạo ticket] --> B[01 Điều phối]
 B -->|UEBA| C[Find UEBA Source IP]
 C -->|Ghi bằng chứng| J[Jira]
 B -->|Gọi sau tra log hoặc trực tiếp| D[02 Enrichment]
 D -->|Ghi chú| J
 B -->|Liên kết hoặc ghi chú| J
 E[Jira hoàn tất duyệt] --> F[03 Response]
 F -->|Ca thử được phép ghi| J
 G[Lịch 10 phút] --> H[04 Watchdog]
 H -->|Mỗi ticket| I[04A Reminder]
 I -->|Nhắc nội bộ| J
```

| Cấu trúc từng luồng | Dữ liệu vào | Điểm kết thúc |
|---|---|---|
| [01 · Jira Alert Processor MVP](01.md) | Webhook tạo ticket | Lưu mốc, liên kết, ghi chú hoặc gọi workflow con |
| [Find UEBA Source IP](lookup.md) | Hai nhánh thành công và thất bại | Cập nhật IP và năm trường bằng chứng |
| [02 · Incident Enrichment](02.md) | Mã ticket từ 01 | Ghi kết quả VirusTotal và lưu cache |
| [03 · Response Executor](03.md) | Webhook quyết định Jira | Dừng, đề nghị rà soát hoặc ghi Manual Review trên ticket thử |
| [04 · Case Watchdog](04.md) | Lịch chạy | Chuyển từng ticket đủ tuổi sang 04A |
| [04A · Watchdog Reminder per Ticket](04A.md) | Một phần tử trong danh sách Jira | Ghi chú một lần theo khóa cache |

## Phạm vi và cách dựng lại

[Mở sáu bản JSON đã lọc, sơ đồ đầy đủ và hướng dẫn khôi phục](workflows/README.md). Các trang giải thích tóm lược đường chạy chính. Sơ đồ trong workflows giữ cả node rời và điều kiện từng dây. Hai nhánh UEBA cùng gọi Find UEBA Source IP.

1. Đối chiếu [trường Jira](../jira/README.md). Dùng kết nối Jira có quyền đọc ticket, ghi chú nội bộ, tạo liên kết và sửa trường theo từng chức năng. Các đường dẫn API trong tài liệu tính từ địa chỉ Jira của môi trường.
2. Tạo kết nối Indexer chỉ đọc ở runtime nội bộ, kiểm tra DNS và CA. Dùng kết nối VirusTotal riêng. Với HTTP JSON, đặt `Accept` và `Content-Type` là `application/json`. Giữ kiểm tra TLS.
3. Dựng 04A trước 04, dựng 02 và tra log trước 01. Dựng 03 độc lập. Gắn lại workflow con theo ID của môi trường mới. Giữ nguyên nhãn node mà Python đọc.
4. Kiểm tra bằng mẫu trong từng trang. So sánh HTTP status và nội dung Jira. `success=true` của HTTP app từng đi kèm lỗi 400. `execution_id` của subflow chỉ xác nhận đã gọi. Kiểm tra Debug của workflow con trước khi kết luận.
5. Khi lưu bản xuất, thay webhook, thông tin xác thực, URL riêng, dữ liệu chạy thử và định danh tổ chức bằng biến cấu hình. Giữ bản gốc ngoài thư mục công khai.
