# Giá trị phản ứng mặc định trong Jira

| Flow | Bắt đầu và điều kiện | Thao tác |
|---|---|---|
| [MSS - Set Default Response Action](default-response-action.sanitized.json) | Work item created, JQL lọc dự án MSS, issue type 10003 và Response Action trống | Đặt Monitor Only, đọc lại ticket. Nếu Agent Name có dữ liệu và Response Target trống, điền Response Target từ Agent Name |
| [MSS - Set Response Target](set-response-target.sanitized.json) | Agent Name hoặc Response Action thay đổi, đọc lại ticket. Kiểm tra issue type 10003, Monitor Only, Agent Name có dữ liệu và Response Target trống | Điền Response Target từ Agent Name |

Hai flow dùng `{{issue.customfield_10094}}` để lấy Agent Name. Cấu hình trong JSON giữ ID trường và loại ticket của môi trường kiểm thử để tham chiếu. Khi dựng trên site khác, kiểm tra phạm vi dự án và thay các ID theo site đích.

Hai bản export đều có `canOtherRuleTrigger: false`. Vì vậy, flow thứ hai không được cấu hình để chạy do thay đổi từ một flow Automation khác. Flow thứ nhất có bước tự điền Response Target sau khi đặt mặc định, nếu Agent Name đã có lúc đọc lại. Action Status và SOAR Status được thiết lập qua các cấu hình khác, chẳng hạn bước Create work item của flow UEBA.

Các file đã bỏ định danh site, tác giả, tài khoản chạy flow và metadata kết nối. Đây là tài liệu tham chiếu từ export, chưa thử import hoặc chạy trên site khác.
