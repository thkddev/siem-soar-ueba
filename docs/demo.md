# Chạy demo và đối chiếu kết quả

## VPN ngoài giờ

Trên Wazuh Manager của môi trường kiểm thử, xác nhận đã có rule VPN `100120`, cấu hình đọc `/var/log/vpn-events.json` và integration đã cho phép rule này. Ghi một sự kiện mẫu:

```bash
printf '{"event_type":"vpn_login","outcome":"success","username":"vpn-demo","src_ip":"192.0.2.10","event_time":"%sT21:50:00+07:00","session_id":"vpn-demo-%s"}\n' \
  "$(TZ=Asia/Ho_Chi_Minh date +%F)" "$(date +%s%N)" \
  | sudo tee -a /var/log/vpn-events.json
```

Lọc `rule.id: "100120"` trong Discover. Kiểm tra ticket có cùng rule, tài khoản và ID cảnh báo. Kiểm tra `Response Action = Monitor Only`, `Response Target` khớp Agent Name, `Action Status = Not Started`, `SOAR Status = Pending`. Audit log Jira và Debug Shuffle phải trỏ tới cùng ticket.

## OpenSearch UEBA với dữ liệu mẫu

Mở [tập lệnh Dev Tools](../opensearch/ueba-ssh-demo.devtools.txt), chạy từng request `PUT`, `POST _bulk`, `GET _count` trên index demo của môi trường kiểm thử. Số bản ghi mong đợi là 4.385. Dùng [cấu hình detector mẫu](../opensearch/README.md) để chạy Historical analysis.

## Phê duyệt và thử Workflow 03

Chọn ticket kiểm thử có log gốc và dùng hành động Monitor Only. Gửi yêu cầu duyệt trên Jira rồi xác nhận Debug Shuffle có đúng mã ticket, `approval_match: true` và `evidence_match: true`. Xác nhận `execute_response: false`. Kiểm tra `jira_update_preview` trước khi thử ghi trạng thái trên một ticket được chỉ định.

## Bằng chứng Windows

Trong Discover, lọc Windows Agent và Event ID 4625 để xác minh log. Rule `100191` đã có kết quả trong phạm vi môi trường kiểm thử. Ca Active Response riêng đã ghi nhận firewall tạo rule theo IP mẫu. Tài liệu hiện chưa xác minh gỡ chặn tự động hoặc thực thi firewall từ Workflow 03.
