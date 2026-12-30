# Wazuh SIEM

Manager thu log Linux, Windows Agent và dữ liệu VPN mẫu. Indexer lưu dữ liệu cảnh báo để Dashboard, OpenSearch UEBA và Shuffle có thể truy vấn.

| Rule | Vai trò |
|---|---|
| `100120` | VPN đăng nhập thành công ngoài giờ. Giờ làm việc từ 08:00 đến 18:00 theo giờ Việt Nam. |
| [`100100`](windows-jira-event-rule.xml) | Alert mẫu Windows Application cho luồng Jira. Rule cha 60602, Event ID 100, provider Wazuh-Event-Demo. |
| `60122` | Rule mặc định ghi nhận đăng nhập Windows thất bại. |
| `100191` | Custom rule xác định sự kiện 4625, logon type 3 và IP thử nghiệm đã cấu hình trên Manager. |
| `100190` | Rule riêng cho ca thử Windows Active Response với log mẫu. |

Mẫu thu log VPN nằm trong [vpn-localfile.example.xml](vpn-localfile.example.xml). Ghép cấu hình vào file quản lý Wazuh của môi trường môi trường kiểm thử theo cấu trúc hiện tại. Với `custom-jira`, dữ liệu VPN dùng `data.username` và `data.src_ip`. Agent lấy từ `agent.name`. Rule và ID cảnh báo nằm trong cảnh báo Wazuh gốc. Dữ liệu Windows có thể dùng `data.win.eventdata.ipAddress` và `data.win.eventdata.targetUserName`.

Phần tử rule 100120 trong [vpn_rules.xml](vpn_rules.xml) lấy từ Manager. Thẻ group bao ngoài được dựng theo nhóm vpn_authentication hiển thị trên ticket. Rule dùng bộ giải mã JSON và xét giờ ghi trong event_time, đúng định dạng có giây và hậu tố +07:00. Sự kiện thành công khớp từ 00:00 đến trước 08:00 và từ 18:00 đến hết ngày. Xem [script tạo ticket Jira](custom-jira). Xem [danh mục cần export](../docs/artefacts.md).

## Chuyển alert VPN sang Jira

Khi sự kiện VPN khớp rule `100120`, Manager tạo alert mức 7. ID này nằm trong [bộ lọc của custom-jira](custom-jira.integration.excerpt.xml) cùng với `100100`. Manager chọn alert để giao cho script `/var/ossec/integrations/custom-jira`. Script dựng nội dung ticket rồi gọi Jira REST API. Đã ghi nhận ticket VPN chứa Rule ID 100120, username và Source IP.

File XML là cấu hình rút gọn từ ossec.conf cho hai rule được trình bày trong repo.

## Cấu hình script custom-jira

Bản công khai đọc JIRA_EMAIL, JIRA_PROJECT_KEY và JIRA_ISSUE_TYPE_ID từ môi trường tiến trình integration trên Manager. Cấp các giá trị này cho dịch vụ Wazuh trong môi trường triển khai. Wazuh truyền lần lượt đường dẫn file alert, API token và URL Jira qua ba đối số như bản môi trường kiểm thử. Các mã custom field trong script thuộc sơ đồ trường của môi trường kiểm thử.

Đã kiểm thử ngoại tuyến bằng một alert VPN mẫu. Script tạo yêu cầu POST với project, Source IP, Username, Agent Name, Raw Wazuh Alert và Sample Raw Log.

## Rule Windows thử tích hợp Jira

[Rule 100100](windows-jira-event-rule.xml) dùng dữ liệu Windows đã khớp rule cha `60602`. Thẻ group ngoài là phần bao mẫu cho file XML. Nếu đã có ID 100100 trong local_rules.xml, giữ một bản duy nhất. Cấu hình integration chọn ID này và flow Jira chuyển sang Shuffle khi summary chứa `[Rule 100100]`. Đã kiểm tra XML và ID trong repo. Chưa chạy lại rule này trên Manager ở bước bổ sung.

## Ghi chú khi dựng lại

- [Rule Windows 100191](windows-network-login.rules.example.xml) dùng IP tài liệu. Thay IP trong rule 100191 nếu cần tái hiện với địa chỉ nguồn của môi trường được phép giám sát. Rule 100191 đã có một alert.
- Bản repo dùng provider `Wazuh-Event-Demo` cho rule 100100. Khi dùng rule mẫu, cấu hình sự kiện Windows với cùng provider. Các file VPN mẫu, cấu hình thu log và bảng ánh xạ trong custom-jira cùng dùng tên `vpn-events.json`. Đối chiếu lại tên nguồn và cache khi áp dụng vào môi trường có dữ liệu cũ.
