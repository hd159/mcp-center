# MCP Center

Một máy chủ MCP cục bộ cho Codex, coding agent và ứng dụng Python. Dùng **stdio** cho từng agent hoặc **Streamable HTTP** để nhiều ứng dụng trên cùng máy dùng chung một tiến trình.

| Bạn muốn | Bắt đầu ở đây |
| --- | --- |
| Gọi Tencent ADP, OpenAI-compatible hoặc Ollama | [Cấu hình provider](docs/providers.md) |
| Kết nối nhiều client trên cùng máy | [Streamable HTTP](docs/http.md) |
| Chuẩn bị prompt cho Gemini và Google Flow | [Chrome Extension](docs/chrome.md) |
| Thêm provider, chạy test hoặc cập nhật lệnh cũ | [Hướng dẫn phát triển](docs/development.md) |

## Chạy thử trong một phút

Cần Git và uv. Chạy các lệnh sau từ thư mục gốc của repo. Bài kiểm tra này không cần API key và không tiêu thụ credit.

```bash
uv sync --locked
uv run --locked python -m scripts.smoke
```

Nếu kết nối thành công, client in tên bốn công cụ.

| Công cụ | Tác dụng |
| --- | --- |
| `list_providers` | Xem cấu hình cục bộ, không gọi API. |
| `ask` | Gửi prompt đến provider đã chọn. Có thể tiêu thụ credit. |
| `browser_prepare` | Lưu bản nháp để bạn xem trong Chrome. |
| `browser_result` | Xem trạng thái và phần văn bản bạn chủ động chia sẻ. |

## Kết nối Codex qua stdio

Nếu đã đăng ký MCP Center ở cùng đường dẫn, bạn chỉ cần mở phiên Codex mới. Khi cài lần đầu, đặt biến môi trường theo [hướng dẫn provider](docs/providers.md) rồi chạy trong Bash với Codex CLI.

```bash
PYTHON="$(uv run --locked python -c 'import sys; print(sys.executable)')"
SERVER="$(uv run --locked python -c 'from pathlib import Path; print(Path("center.py").resolve())')"
codex mcp add mcp-center -- "$PYTHON" -Es "$SERVER"
codex mcp get mcp-center
```

Trong phiên mới, thử yêu cầu **Dùng mcp-center gọi list_providers**. Để gỡ cấu hình, chạy `codex mcp remove mcp-center`.

## Cấu trúc dự án

```text
mcp-center/
├── center.py             Điểm khởi chạy MCP cho Codex và HTTP
├── bridge.py             Native Messaging host và hàng đợi bản nháp
├── mcp_center/
│   ├── providers/        Tencent ADP và Chat Completions
│   └── web_transport.py  Xác thực Bearer và HTTP trên loopback
├── extension/            Giao diện Chrome, nạp bằng Load unpacked
├── examples/             Client Python mẫu
├── scripts/              Cài đặt Chrome và kiểm tra kết nối
├── tests/                Kiểm thử tự động không gọi API trả phí
├── docs/                 Hướng dẫn theo từng tác vụ
├── pyproject.toml        Khai báo Python và thư viện
└── uv.lock               Phiên bản phụ thuộc đã khóa
```

## Phạm vi sử dụng

MCP Center dành cho một người dùng. Các client có cùng token HTTP dùng chung quyền và ngân sách. Chỉ gửi nội dung bạn được phép chia sẻ. Không lưu khóa trong Git hoặc prompt. Với Chrome, bạn kiểm tra và tự bấm gửi hoặc tạo video.
