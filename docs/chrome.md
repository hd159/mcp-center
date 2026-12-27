# MCP Studio cho Chrome trên Windows

Chạy các lệnh từ thư mục gốc. [Mở thư mục extension](../extension/).

Để đăng ký host cho tài khoản Windows, chạy `uv sync --locked` và `uv run --locked python -m scripts.install_chrome` trong thư mục dự án. Không di chuyển thư mục sau khi cài. Mở chrome://extensions, bật Developer mode, chọn Load unpacked và chọn thư mục extension chứa manifest.json. Ghim MCP Studio. ID dự kiến là aloldjbkppmaakpnmmhpmdcefoijjagm. Khi nâng cấp, tải lại extension và khởi động lại MCP.

1. Agent gọi `browser_prepare(target="gemini", prompt="Giải thích async/await")` hoặc target `flow`. Giữ lại id trả về.
2. Mở popup, chọn bản nháp rồi Mở trang. Với Flow, mở dự án muốn dùng. Chọn ô nhập trống rồi mở lại popup, chọn đúng bản nháp và bấm Điền vào tab. Nếu trang không nhận văn bản, dùng Sao chép rồi tự dán. Kiểm tra và tự gửi trên trang.
3. Để trả kết quả, mở popup, chọn đúng bản nháp, mở Chia sẻ phản hồi với agent, dán văn bản rồi xác nhận. Agent gọi `browser_result(job_id="UUID")`. inserted chỉ có nghĩa đã thử điền. shared nghĩa người dùng đã chia sẻ. Không tự lấy video hoặc nội dung trang.
4. Xóa bản nháp trong popup khi xong. Dữ liệu văn bản lưu trong SQLite không mã hóa tại %LOCALAPPDATA%/McpCenter/studio.db, tối đa 50 mục. Dọn mục quá 24 giờ khi có truy cập tiếp theo. Các client cùng tài khoản Windows dùng chung dữ liệu. Không lưu bí mật. Khi điền, trang có thể nhận nội dung ngay trước khi bấm gửi.

Kiểm tra bằng `uv run --locked python -m scripts.smoke_chrome` khi HTTP đang chạy. Test này mô phỏng phía extension, gọi host đã đăng ký bằng giao thức native thật, không mở trang Google. Muốn gỡ, xóa extension khỏi Chrome và chạy `uv run --locked python -m scripts.install_chrome --remove`. Thao tác này không xóa dữ liệu SQLite.
