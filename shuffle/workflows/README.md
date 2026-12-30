# Sáu workflow Shuffle đã lọc thông tin riêng

| Workflow | JSON | Action | Trigger kể cả subflow | Đường nối | Điều kiện |
|---|---|---:|---:|---:|---:|
| [01 - Jira Alert Processor MVP](01.md) | [JSON](01.json) | 16 | 6 | 18 | 19 |
| [02 - Incident Enrichment](02.md) | [JSON](02.json) | 6 | 0 | 4 | 4 |
| [03 - Response Executor](03.md) | [JSON](03.json) | 12 | 1 | 10 | 12 |
| [04 - Case Watchdog](04.md) | [JSON](04.json) | 5 | 2 | 4 | 2 |
| [04A - Watchdog Reminder per Ticket](04A.md) | [JSON](04A.json) | 4 | 0 | 2 | 2 |
| [Find UEBA Source IP](lookup.md) | [JSON](lookup.json) | 5 | 0 | 3 | 7 |

## Khôi phục trong môi trường thử

1. Nhập **02**, **lookup** và **04A** trước. Tiếp theo nhập **01**, **04** và **03**. Giữ webhook và lịch ở trạng thái dừng trong lúc cấu hình.
2. Gán kết nối Jira, VirusTotal và Indexer trong Shuffle. Chọn runtime nội bộ cho truy vấn Indexer. Tạo webhook mới cho 01 và 03 rồi thay địa chỉ đích ở hai rule Jira tương ứng. Giữ xác minh TLS bật.
3. Bản xuất tự lọc của Shuffle để trống URL HTTP. Dùng bảng dưới để dựng lại đường dẫn theo môi trường. Kiểm tra ID trường Jira, JQL và quyền truy cập trước khi chạy.
4. Chọn lại workflow con nếu Shuffle cấp ID mới khi nhập. Trong 01, hai node tra log đều gọi lookup, bắt đầu ở Find_UEBA_Source_IP, với check_result=true. Ba node enrichment gọi 02 tại Read_Jira_Ticket. Trong 04, Shuffle_Workflow_1 gọi 04A tại Check_Watchdog_Reminder. Các lần gọi enrichment và 04A có check_result=false.
5. Đối chiếu các dây với từng trang sơ đồ. Thử trên ticket mẫu trước khi bật lịch. Chưa thử import hoặc chạy trên tenant khác.

| Node | Đường dẫn cần cấu hình lại |
|---|---|
| 01 http_1, 03 Read_Jira_Ticket | `/rest/api/3/issue/$exec.issue.key` |
| 02 Read_Jira_Ticket | `/rest/api/3/issue/$exec.issue_key` |
| 01 Read_Anchor_Ticket | `/rest/api/3/issue/$find_related_ticket.value?fields=created` |
| 01 Link_Related_Tickets | `/rest/api/3/issueLink` |
| Add_Internal_Note, Add_VirusTotal_Note, Add_Approval_Note, Add_Watchdog_Note | `/rest/servicedeskapi/request/{key}/comment`. Dùng mã từ ticket hiện tại. Trong 04A lấy `$exec.key` |
| 03 Verify_Jira_Approval | `/rest/servicedeskapi/request/$exec.issue.key/approval` |
| 03 Read_Jira_Editmeta | `/rest/api/3/issue/$exec.issue.key/editmeta` |
| 03 Update_Jira_Response_Status và hai PUT của lookup | `/rest/api/3/issue/$exec.issue.key` |
| 04 Find_Overdue_Tickets | `/rest/api/3/search/jql` và [bộ lọc](../04.md) |
| lookup Find_UEBA_Source_IP | `/wazuh-alerts-*/_search` trên Indexer |

## Những điểm cần đối chiếu

- Giữ cả node cũ và dây chưa nối vào luồng chính. Trong 01, nhánh VirusTotal cũ đứng riêng. Nhánh Check_Source_IP vẫn có thể ghi chú trước khi UEBA trả IP. Hai dây từ lookup sang enrichment không kiểm tra HTTP 204.
- Trong 03, dây từ Check_Latest_Approval kiểm tra `$check_latest_approval.success.status`. Debug đã ghi nhận `success` dạng boolean. Kiểm tra lại đường dẫn `$check_latest_approval.success` nếu bước cache bị bỏ qua. Add_Approval_Note đang ngắt.
- Trong 04, nhóm ba node nhắc cũ không nối với lịch. Nhánh theo lịch gọi 04A. Chưa thấy vòng đọc trang tiếp theo.
- Mã công khai giữ tên node, vị trí, phiên bản app, tham số nghiệp vụ và điều kiện. Đã thay ID workflow, node và dây, nối lại startnode theo điểm bắt đầu của workflow con vì ID trong bản xuất không khớp. Đã bỏ ảnh, metadata riêng, webhook, kết nối và dữ liệu chạy mẫu. Trường URL và xác thực để trống. Workflow 03 dùng tên miền mẫu và để trống ticket được phép ghi. Không đưa bản gốc vào Git.

Bản công khai lược bỏ trạng thái cấp workflow trong metadata xuất. Các webhook và lịch vẫn ở trạng thái dừng.
