# Streamable HTTP

Chạy từ thư mục gốc. Nếu đã có `MCP_CENTER_TOKEN` thì giữ nguyên và chỉ chạy lệnh khởi động. Khi cài mới, tạo token một lần rồi cấp cùng giá trị cho server và client qua biến môi trường.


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

Ứng dụng Python có thể dùng `await client.call("list_providers", {})` từ `examples/client.py` với `from examples import client`. Ví dụ chạy nhanh

```bash
uv run --locked python -m examples.client
uv run --locked python -m examples.client --provider tencent-adp --prompt "Reply only OK"
uv run --locked python -m examples.client --provider openai-compatible --prompt "Reply only OK"
```

Đây là MCP endpoint, không phải REST chat endpoint. Client chỉ cần token MCP. Chỉ chia sẻ với ứng dụng backend đáng tin của cùng người dùng. Mọi client có token đều dùng được mọi provider và cùng ngân sách. Từ chối request có Origin, không đưa khóa vào frontend. Không mở port ra LAN hoặc Internet. Các máy khác cần hạ tầng truy cập riêng với TLS và quản lý quyền. Không có tự khởi động hay tự thử lại request tính phí.
