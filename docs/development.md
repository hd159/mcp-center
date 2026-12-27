# Phát triển MCP Center

## Chạy kiểm thử

Chạy trong thư mục gốc bằng môi trường đã đồng bộ với `uv sync --locked`.

```bash
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m unittest -v
uv run --locked python -m scripts.smoke
```

Các test HTTP dùng máy chủ Chat Completions giả lập trên loopback. Để kiểm tra Native Messaging trên Windows, đăng ký [Chrome host](chrome.md), chạy [HTTP](http.md) rồi thử `uv run --locked python -m scripts.smoke_chrome`. Lệnh này mô phỏng extension, không gửi nội dung tới Google.

## Lệnh thay đổi sau khi sắp xếp thư mục

Giữ tiền tố `uv run --locked` khi dùng các lệnh sau. Các tham số như `--live` hoặc `--remove` đặt ở cuối.

| Trước | Hiện tại |
| --- | --- |
| `python client.py` | `python -m examples.client` |
| `python install_chrome.py` | `python -m scripts.install_chrome` |
| `python smoke.py` | `python -m scripts.smoke` |
| `python smoke_chrome.py` | `python -m scripts.smoke_chrome` |

Giữ nguyên đường dẫn `center.py`, `bridge.py` và `extension/` để cấu hình Codex và Chrome tiếp tục hoạt động. Khi chuyển toàn bộ repo sang máy khác, tạo lại môi trường và đăng ký lại các đường dẫn tuyệt đối.

## Thêm provider

1. Tạo adapter trong [mcp_center/providers](../mcp_center/providers/) theo mẫu [Tencent ADP](../mcp_center/providers/adp.py).
2. Triển khai `Provider` trong [center.py](../center.py) với `key_name`, `description` và `async ask(key, prompt, session)`. Trả về `text` và `usage`. Không nhận khóa hoặc URL tùy ý từ lời gọi tool.
3. Đăng ký ID trong `providers` hoặc `configure()`. Bổ sung test định tuyến trong [test_center.py](../tests/test_center.py) và kiểm thử giao thức trong [test_http.py](../tests/test_http.py).
4. Khởi động lại server và kiểm tra `list_providers`.

## Tệp cục bộ

uv tạo `.venv/`. Trình cài Chrome tạo `.native/` chứa đường dẫn riêng của máy. Không đưa hai thư mục này, `client.local.json`, khóa hay dữ liệu phiên vào Git.
