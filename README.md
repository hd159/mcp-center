# MCP Center

Máy chủ MCP qua stdio dùng cho một người trên máy cục bộ. Tencent ADP là provider thật đầu tiên. Máy chủ nhận SSE từ ADP và trả một kết quả cuối cho agent. Không mở cổng mạng.

## Dùng từ Codex

Trong phiên mới, yêu cầu “Dùng mcp-center gọi list_providers, sau đó gọi ask với provider tencent-adp và prompt Reply only OK”. Gỡ đăng ký bằng `codex mcp remove mcp-center`.

## Máy khác và client khác

Chạy `uv sync --locked` ở thư mục này. Đặt ADP_APP_KEY trong môi trường của server hoặc biến User của Windows. Dùng AppKey của app đã publish. Không đưa khóa vào prompt hay Git. Trên máy hiện tại, client có trường mcpServers có thể ghép cấu hình từ client.local.json. Trên máy khác thay bằng đường dẫn tuyệt đối đến Python của .venv và center.py. Linux và macOS dùng .venv/bin/python. Client cần hỗ trợ MCP stdio. Với client chỉ hỗ trợ HTTP cần thêm gateway có xác thực.

Chạy `uv run --locked python smoke.py` để kiểm tra giao thức. Thêm `--live` để gửi một câu hỏi có tiêu thụ credit. Kiểm thử offline bằng `uv run --locked python -m unittest`.

## Công cụ

- `list_providers()` trả về các provider đã đăng ký. configured chỉ kiểm tra sự hiện diện của khóa.
- `ask(provider="tencent-adp", prompt="...")` gửi nội dung ra ngoài. Kết quả có text, usage và conversation_id. Truyền lại UUID này cho lần hỏi tiếp theo trong cùng phiên. Để trống khi đổi người dùng hoặc chủ đề. Giới hạn 64.000 ký tự mỗi prompt. Không tự gửi lại nếu lỗi để tránh tính phí trùng.

Chỉ gửi dữ liệu được phép chia sẻ với provider. Kiểm tra kết quả trước khi chạy lệnh do model đề xuất. Gói ADP dùng chung hạn mức giữa các ứng dụng. Máy chủ không áp ngân sách hoặc giới hạn QPM. Không dùng chung tiến trình này như dịch vụ nhiều người dùng.

## Thêm provider

Tạo module triển khai Provider trong center.py theo mẫu adp.py. Đặt key_name riêng, mô tả và hàm async ask(key, prompt, session) trả dict gồm text và usage. Giới hạn endpoint trong adapter, không nhận URL hoặc khóa từ tool. Đăng ký đối tượng trong providers với ID riêng, thêm test mô phỏng trong test_center.py rồi khởi động lại client. Mỗi app ADP bổ sung cũng có thể dùng một lớp con của TencentADP với tên biến khóa riêng.

Nếu di chuyển thư mục, tạo lại .venv và cập nhật đường dẫn trong client. Đăng ký lại bằng `codex mcp add mcp-center -- /absolute/path/to/python -Es /absolute/path/to/center.py`.
