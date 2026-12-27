# Cấu hình provider

Đặt biến môi trường cho tiến trình chạy MCP rồi khởi động lại. Trên Windows, server cũng đọc biến User nếu tiến trình chưa có biến tương ứng. Server không tự đọc tệp .env.

## Tencent ADP

Publish ứng dụng ADP, lấy AppKey của ứng dụng rồi đặt `ADP_APP_KEY`. Khóa TokenHub không dùng được ở đây. Ví dụ trong Bash cho một lần kiểm thử có tiêu thụ credit

```bash
read -rsp 'ADP AppKey: ' ADP_APP_KEY
export ADP_APP_KEY
uv run --locked python -m scripts.smoke --live
```

Dùng `ask(provider="tencent-adp", prompt="...")`. Kết quả gồm `text`, `usage` và `conversation_id`. Truyền lại ID cho lượt tiếp theo, bỏ qua khi bắt đầu chủ đề mới. Mỗi prompt tối đa 64.000 ký tự. Nếu bị timeout, kiểm tra mức sử dụng trước khi gửi lại.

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
