# MCP Center

Máy chủ MCP qua stdio hoặc Streamable HTTP dùng cho một người trên máy cục bộ. Tencent ADP là provider thật đầu tiên. Máy chủ nhận SSE từ ADP và trả một kết quả cuối cho agent. Mặc định stdio không mở cổng.

## Dùng từ Codex

Trong phiên mới, yêu cầu “Dùng mcp-center gọi list_providers, sau đó gọi ask với provider tencent-adp và prompt Reply only OK”. Gỡ đăng ký bằng `codex mcp remove mcp-center`.

## Máy khác và client khác

Chạy `uv sync --locked` ở thư mục này. Đặt ADP_APP_KEY trong môi trường của server hoặc biến User của Windows. Dùng AppKey của app đã publish. Không đưa khóa vào prompt hay Git. Trên máy hiện tại, client có trường mcpServers có thể ghép cấu hình từ client.local.json. Trên máy khác thay bằng đường dẫn tuyệt đối đến Python của .venv và center.py. Linux và macOS dùng .venv/bin/python. Client cần hỗ trợ MCP stdio. Xem hướng dẫn HTTP bên dưới.

Chạy `uv run --locked python smoke.py` để kiểm tra giao thức. Thêm `--live` để gửi một câu hỏi có tiêu thụ credit. Kiểm thử offline bằng `uv run --locked python -m unittest`.

## Công cụ

- `list_providers()` trả về các provider đã đăng ký. configured chỉ kiểm tra sự hiện diện của khóa.
- `ask(provider="tencent-adp", prompt="...")` gửi nội dung ra ngoài. Kết quả có text, usage và conversation_id. Truyền lại UUID này cho lần hỏi tiếp theo trong cùng phiên. Để trống khi đổi người dùng hoặc chủ đề. Giới hạn 64.000 ký tự mỗi prompt. Không tự gửi lại nếu lỗi để tránh tính phí trùng.

Chỉ gửi dữ liệu được phép chia sẻ với provider. Kiểm tra kết quả trước khi chạy lệnh do model đề xuất. Gói ADP dùng chung hạn mức giữa các ứng dụng. Máy chủ không áp ngân sách hoặc giới hạn QPM. Không dùng chung tiến trình này như dịch vụ nhiều người dùng.

## Thêm provider

Tạo module triển khai Provider trong center.py theo mẫu adp.py. Đặt key_name riêng, mô tả và hàm async ask(key, prompt, session) trả dict gồm text và usage. Giới hạn endpoint trong adapter, không nhận URL hoặc khóa từ tool. Đăng ký đối tượng trong providers với ID riêng, thêm test mô phỏng trong test_center.py rồi khởi động lại client. Mỗi app ADP bổ sung cũng có thể dùng một lớp con của TencentADP với tên biến khóa riêng.

Nếu di chuyển thư mục, tạo lại .venv và cập nhật đường dẫn trong client. Đăng ký lại bằng `codex mcp add mcp-center -- /absolute/path/to/python -Es /absolute/path/to/center.py`.

## v0.2.0 · Streamable HTTP

Chạy từ thư mục dự án sau khi `uv sync --locked`. Máy Windows đã cài có MCP_CENTER_TOKEN ở biến User. Trên máy khác tạo token ngẫu nhiên riêng và chia sẻ qua kho bí mật của các client tin cậy. Ví dụ cho Bash trong một phiên mới trên máy khác

```bash
export MCP_CENTER_TOKEN="$(uv run --locked python -c 'import secrets; print(secrets.token_urlsafe(32))')"
uv run --locked python center.py --http
```

Địa chỉ mặc định là http://127.0.0.1:8765/mcp. Dùng --port để đổi cổng. Chỉ chạy một tiến trình cho mỗi cổng. Dừng bằng Ctrl+C nếu chạy foreground. Nếu chạy nền trên Windows, xác minh PID và đường dẫn center.py trong Task Manager trước khi kết thúc tiến trình. Khởi động lại sau khi đổi biến hoặc khởi động lại máy.

Mỗi client hỗ trợ MCP Streamable HTTP dùng cùng URL và header Authorization với giá trị `Bearer <MCP_CENTER_TOKEN>` lấy từ môi trường. Terminal cũ có thể chưa nhận biến User mới. Với Codex muốn chuyển từ stdio sang HTTP, chỉ thay mục mcp-center sau khi đảm bảo tiến trình Codex đã có biến môi trường

```toml
[mcp_servers.mcp-center]
url = "http://127.0.0.1:8765/mcp"
bearer_token_env_var = "MCP_CENTER_TOKEN"
```

Ứng dụng Python có thể dùng `await client.call("list_providers", {})` từ client.py. Ví dụ chạy nhanh

```bash
uv run --locked python client.py
uv run --locked python client.py --provider tencent-adp --prompt "Reply only OK"
uv run --locked python client.py --provider openai-compatible --prompt "Reply only OK"
```

Đây là MCP endpoint, không phải REST chat endpoint. Client chỉ cần token MCP. Chỉ chia sẻ với ứng dụng backend đáng tin của cùng người dùng. Mọi client có token đều dùng được mọi provider và cùng ngân sách. Từ chối request có Origin, không đưa khóa vào frontend. Không mở port ra LAN hoặc Internet. Các máy khác cần hạ tầng truy cập riêng với TLS và quản lý quyền. Không có tự khởi động hay tự thử lại request tính phí.

## Provider openai-compatible

Hỗ trợ Chat Completions dạng văn bản. Đặt các biến sau cho tiến trình server rồi khởi động lại. Để dùng cả stdio và HTTP, cấu hình cho cả hai tiến trình. Server thêm /chat/completions vào base URL. Model và URL do chủ máy chọn. Chỉ dùng URL đáng tin và khóa riêng của endpoint đó.

```bash
export MCP_OPENAI_BASE_URL=https://api.openai.com/v1
export MCP_OPENAI_MODEL='YOUR_MODEL_ID'
read -rsp 'Provider API key: ' MCP_OPENAI_KEY
export MCP_OPENAI_KEY
export MCP_OPENAI_LOCAL=0
```

Hoặc dùng model đã cài trên Ollama với MCP_OPENAI_BASE_URL=http://127.0.0.1:11434/v1, MCP_OPENAI_MODEL bằng tên model và MCP_OPENAI_LOCAL=1. Local mode chỉ dùng loopback và không gửi khóa. Khi chưa đặt model, provider sẽ ẩn. Không tự lấy OPENAI_API_KEY hay TENCENT_API_KEY.

Lịch sử Chat Completions nằm trong RAM mỗi tiến trình, tối đa 64 phiên, 6 cặp hỏi đáp và 64.000 ký tự mỗi phiên. Dùng conversation_id trả về để hỏi tiếp và gửi tuần tự trong cùng phiên. Khởi động lại sẽ mất lịch sử này. Không hỗ trợ Responses API hoặc chuyển tiếp tool calls. HTTP MCP trả một kết quả cuối.

`uv run --locked python -m unittest` chạy test offline với Chat Completions giả lập trên loopback. Không gọi provider trả phí. Để thử thật dùng client.py sau khi cấu hình.

## v0.3.0 · Chrome trên Windows

Trên máy hiện tại, host đã đăng ký. Khi cài bản sao mới, chạy `uv sync --locked` và `uv run --locked python install_chrome.py` trong thư mục dự án. Không di chuyển thư mục sau khi cài. Mở chrome://extensions, bật Developer mode, chọn Load unpacked và chọn thư mục extension chứa manifest.json. Ghim MCP Studio. ID dự kiến là aloldjbkppmaakpnmmhpmdcefoijjagm. Khi nâng cấp, tải lại extension và khởi động lại MCP.

1. Agent gọi `browser_prepare(target="gemini", prompt="Giải thích async/await")` hoặc target `flow`. Giữ lại id trả về.
2. Mở popup, chọn bản nháp rồi Mở trang. Với Flow, mở dự án muốn dùng. Chọn ô nhập trống rồi mở lại popup, chọn đúng bản nháp và bấm Điền vào tab. Nếu trang không nhận văn bản, dùng Sao chép rồi tự dán. Kiểm tra và tự gửi trên trang.
3. Để trả kết quả, mở popup, chọn đúng bản nháp, mở Chia sẻ phản hồi với agent, dán văn bản rồi xác nhận. Agent gọi `browser_result(job_id="UUID")`. inserted chỉ có nghĩa đã thử điền. shared nghĩa người dùng đã chia sẻ. Không tự lấy video hoặc nội dung trang.
4. Xóa bản nháp trong popup khi xong. Dữ liệu văn bản lưu trong SQLite không mã hóa tại %LOCALAPPDATA%/McpCenter/studio.db, tối đa 50 mục. Dọn mục quá 24 giờ khi có truy cập tiếp theo. Các client cùng tài khoản Windows dùng chung dữ liệu. Không lưu bí mật. Khi điền, trang có thể nhận nội dung ngay trước khi bấm gửi.

Kiểm tra bằng `uv run --locked python smoke_chrome.py` khi HTTP đang chạy. Test này mô phỏng phía extension, gọi host đã đăng ký bằng giao thức native thật, không mở trang Google. Muốn gỡ, xóa extension khỏi Chrome và chạy `uv run --locked python install_chrome.py --remove`. Thao tác này không xóa dữ liệu SQLite.
