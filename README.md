# Tích hợp SOC với Wazuh, OpenSearch, Jira và Shuffle

Dự án tích hợp các thành phần SOC từ thu thập log đến quản lý sự cố và điều phối phản ứng. Dự án sử dụng Wazuh cho SIEM, OpenSearch cho phân tích hành vi, Jira Service Management cho ticket và Shuffle cho SOAR.

## Kiến trúc

```mermaid
flowchart LR
    A["Nguồn log"] --> B["Wazuh · SIEM"]
    B --> C["Rule Wazuh và custom-jira"]
    B --> D["OpenSearch · UEBA"]
    C --> E["Jira · Tạo ticket"]
    D --> E
    E --> F["Shuffle · SOAR"]
    F --> G["Jira · Cập nhật ticket"]
```

UEBA học hành vi từ dữ liệu Wazuh trong OpenSearch. Workflow Shuffle có thể truy vấn lại Indexer để bổ sung bằng chứng khi ticket chỉ chứa kết quả bất thường. Quyết định phê duyệt từ Jira có một webhook riêng để gọi Workflow 03.

## Quá trình xây dựng

| Giai đoạn | Kết quả đã ghi nhận trong môi trường kiểm thử |
|---|---|
| Hạ tầng và thu log | Cấu hình Wazuh Manager, Indexer và Dashboard. Xác minh Windows Agent kết nối và gửi sự kiện đăng nhập thất bại 4625. Thu log SSH và log VPN mẫu trên Manager. |
| Phát hiện bằng rule SIEM | Kiểm thử rule VPN đăng nhập thành công ngoài giờ `100120` và tạo ticket qua `custom-jira`. Xác nhận rule Windows `100191` nhận sự kiện trong phạm vi môi trường kiểm thử. |
| Jira Service Management | Tạo Incident, đặt request type, cấu hình trường Source IP, Agent Name, Rule Name, Alert ID và log gốc. Kiểm thử tự điền Response Action, Response Target, Action Status và SOAR Status trên ticket VPN mới. |
| Shuffle và Jira REST API | Workflow 01 nhận webhook, đọc ticket, kiểm tra cache và điều phối. Workflow con tra Wazuh Indexer, khôi phục IP nguồn và gắn bằng chứng vào Jira. Workflow 02 xử lý tra cứu VirusTotal khi phù hợp. Runtime nội bộ được dùng để truy cập Indexer. |
| Tương quan và giám sát ticket | Tài liệu triển khai ghi nhận ca liên kết ticket theo khóa và cửa sổ hai giờ. Watchdog 04/04A kiểm tra ticket Open và dùng cache để tránh ghi cùng một nhắc nhở nhiều lần. Phạm vi này chưa xác minh chống tạo trùng xuyên cả hai đường vào Jira. |
| UEBA | Kiểm thử bất thường số lượt đăng nhập SSH thành công và thất bại theo tài khoản. Chạy dữ liệu giả lập để quan sát giá trị kỳ vọng, số lượt thực tế, anomaly grade và confidence. OpenSearch Alerting gửi kết quả đạt ngưỡng tới Jira Automation, rồi Jira chuyển ticket sang Shuffle. |
| Phê duyệt và phản ứng | Workflow 03 đã đối chiếu lần duyệt, kiểm tra IPv4/IPv6 và log gốc, thử ca Monitor Only và ghi SOAR Status thành Manual Review. Ca Windows Active Response ghi nhận firewall tạo rule chặn IP mẫu trong thử nghiệm riêng. |

## Ca demo để trình bày

Xem [hướng dẫn chạy và xác minh](docs/demo.md). Xem [danh mục artefact và cấu hình còn thiếu](docs/artefacts.md) trước khi tái triển khai.

1. **VPN ngoài giờ.** Ghi một sự kiện VPN mẫu, tìm rule `100120` trên Wazuh và đối chiếu ticket mới trong Jira. Kiểm tra bốn trường phản ứng được điền tự động.
2. **UEBA SSH.** Dùng dữ liệu mẫu để đối chiếu baseline và cửa sổ có lượt đăng nhập tăng. Theo dõi cảnh báo qua OpenSearch, Jira và Shuffle, rồi xem bằng chứng cập nhật trên ticket.
3. **Phê duyệt Jira.** Gửi một yêu cầu Monitor Only đi duyệt, kiểm tra Workflow 03 nhận đúng mã ticket và lần duyệt, rồi đối chiếu ca đã ghi Manual Review trong Jira.
4. **Windows.** Minh họa sự kiện 4625 từ Windows Agent và ca firewall chặn IP mẫu bằng Wazuh Active Response. Trình bày hai bài thử riêng vì luồng Windows → Jira → Shuffle còn đang xác minh.

## Phần đang phát triển

- Lưu nội dung yêu cầu để xác minh hành động và đối tượng thuộc đúng lần duyệt, kể cả khi ticket bị sửa sau đó.
- Hoàn thiện chống thực thi trùng và kiểm thử các lần chạy đồng thời.
- Tích hợp thao tác chặn IP thật qua Workflow 03, xác minh tác động và gỡ chặn theo thời hạn.
- Mở rộng detector sang hoạt động mạng, tiến trình và truyền dữ liệu theo log thực tế. Đánh giá tài nguyên Indexer và retention trước khi tăng số detector.

## Bố cục repo

| Thư mục | Nội dung |
|---|---|
| `docs/` | Kiến trúc, lộ trình, hướng dẫn cấu hình, ca demo và kết quả kiểm thử. |
| `wazuh/` | Rule và integration đã rà soát, kèm các cấu hình mẫu cần thiết để tái hiện quy trình. |
| `opensearch/` | Detector, monitor, truy vấn và dữ liệu UEBA giả lập. |
| `jira/` | Flow tạo ticket và phê duyệt, bảng trường Jira và payload mẫu. |
| [Shuffle](shuffle/README.md) | [6 workflow JSON đã lọc](shuffle/workflows/README.md), sơ đồ từng node, nhánh điều kiện, payload, Python và ca kiểm thử cho 01, tra log UEBA, 02, 03, 04 và 04A. |
| `evidence/` | Bảng kết quả đã xác minh trong môi trường kiểm thử. |

Các cấu hình phụ thuộc môi trường như URL webhook, mã trường Jira, tài khoản dịch vụ và thông tin kết nối cần được mô tả bằng giá trị mẫu trước khi xuất bản.
