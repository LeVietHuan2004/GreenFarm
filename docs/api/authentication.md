# Module xác thực và tài khoản

## Phạm vi giai đoạn 1

Module dùng access token JWT có thời hạn mặc định 24 giờ và refresh token xoay vòng
mặc định 30 ngày. Refresh token chỉ được lưu dưới dạng SHA-256 trong database; khi
một token đã xoay vòng bị dùng lại, toàn bộ phiên của tài khoản sẽ bị thu hồi.
Đăng ký khách hàng cần xác minh email trước khi đăng nhập. Khôi phục mật khẩu qua email đã được hỗ trợ; đăng nhập Google chưa thuộc phạm vi hiện tại.

Tài khoản đăng ký mới nhận role `customer` và trạng thái `pending` cho đến khi xác minh email. Mật khẩu được
băm bằng BCrypt trước khi lưu.

## Endpoint công khai

| Method | Endpoint | Chức năng |
| --- | --- | --- |
| `POST` | `/api/auth/register` | Tạo tài khoản chờ xác minh và gửi email kích hoạt |
| `POST` | `/api/auth/verify-email` | Xác minh bằng `{ "token": "..." }` |
| `POST` | `/api/auth/resend-verification` | Gửi lại liên kết bằng `{ "email": "..." }` |
| `POST` | `/api/auth/login` | Đăng nhập và nhận JWT |
| `POST` | `/api/auth/refresh` | Đổi refresh token lấy cặp access/refresh token mới |
| `POST` | `/api/auth/logout` | Thu hồi refresh token của phiên hiện tại |
| `GET` | `/api/health` | Kiểm tra backend |

Request đăng nhập có thể gửi thêm `role` để khóa phiên đăng nhập vào đúng cổng:

```json
{
  "email": "user@greenfarm.vn",
  "password": "your-password",
  "role": "customer"
}
```

Các giá trị role hợp lệ là `customer`, `staff`, `delivery_staff` và `admin`.
Nếu mật khẩu đúng nhưng role tài khoản không khớp cổng đã chọn, API trả `403`
với mã `ROLE_MISMATCH`. Trường `role` vẫn là tùy chọn để giữ tương thích với
client API cũ.

## Endpoint cần JWT

Header xác thực:

```http
Authorization: Bearer <access-token>
```

| Method | Endpoint | Chức năng |
| --- | --- | --- |
| `GET` | `/api/users/me` | Lấy hồ sơ hiện tại |
| `PATCH` | `/api/users/me` | Cập nhật hồ sơ |
| `PUT` | `/api/users/me/password` | Đổi mật khẩu |
| `POST` | `/api/users/me/avatar` | Tải ảnh đại diện JPG/PNG/WEBP, tối đa 5 MB |

## Endpoint quản trị

Các endpoint sau yêu cầu permission `manage_users`:

| Method | Endpoint | Chức năng |
| --- | --- | --- |
| `GET` | `/api/admin/users` | Tìm kiếm, lọc vai trò/trạng thái và phân trang người dùng |
| `PATCH` | `/api/admin/users/{userId}` | Đổi role hoặc trạng thái |
| `GET` | `/api/roles` | Danh sách role và permission |

Danh sách người dùng nhận các query tùy chọn `search`, `role`, `status`, `page`,
`size` và `sort`. Backend từ chối việc quản trị viên tự đổi vai trò hoặc trạng
thái của chính mình với mã `SELF_ACCOUNT_PROTECTED`, tránh tự làm mất quyền truy
cập khu vực quản trị.

## Vai trò hiện có

- `admin`: toàn bộ permission hiện có.
- `staff`: quản lý sản phẩm và liên hệ.
- `delivery_staff`: quản lý giao hàng.
- `customer`: không có permission quản trị.

## Bảo vệ đăng nhập

Mỗi lần nhập sai mật khẩu làm tăng bộ đếm thất bại. Lần sai thứ 5 khóa tài khoản
15 phút; đăng nhập đúng sẽ xóa bộ đếm. Các giá trị có thể cấu hình bằng
`LOGIN_MAX_ATTEMPTS` và `LOGIN_LOCK_DURATION_MINUTES`.

API trả lỗi theo một định dạng chung gồm `status`, `code`, `message`, `path` và
`fieldErrors`. Các mã chính gồm `INVALID_CREDENTIALS`, `ACCOUNT_LOCKED`,
`ROLE_MISMATCH`, `ACCESS_DENIED`, `EMAIL_EXISTS` và `VALIDATION_ERROR`.

Email xác minh dùng mã ngẫu nhiên lưu dưới dạng SHA-256, có hiệu lực 24 giờ và chỉ dùng một lần. Tài khoản `pending` không được cấp JWT; sau khi xác minh thành công, khách hàng đăng nhập bằng email và mật khẩu. Có thể yêu cầu gửi lại sau 1 phút. Email gửi qua nhà cung cấp đã cấu hình cho hóa đơn; cần đặt `STOREFRONT_URL` đúng địa chỉ frontend.

Khi áp dụng migration V27, các tài khoản `customer` cũ chưa từng xác minh email được chuyển sang `pending`; họ dùng `/verify-email` để yêu cầu liên kết mới. Tài khoản đã xác minh qua luồng V26 được giữ nguyên. Tài khoản `staff`, `delivery_staff` và `admin` không bị chuyển trạng thái. Phiên cũ của tài khoản chuyển sang `pending` bị từ chối khi gọi API và refresh token không còn dùng được.

Mỗi lần đổi mật khẩu sẽ thu hồi toàn bộ refresh token của tài khoản, vì vậy người
dùng cần đăng nhập lại trên các thiết bị.
# Khôi phục mật khẩu qua email

- `POST /api/auth/forgot-password` nhận `{ "email": "..." }` và trả cùng thông báo cho email có hoặc không có tài khoản đang hoạt động. Mỗi tài khoản có thời gian chờ một phút giữa các yêu cầu.
- Email chứa liên kết `/reset-password#token=...`. Token ngẫu nhiên chỉ được lưu dưới dạng hash, hết hạn sau 30 phút và chỉ dùng một lần. `POST /api/auth/reset-password` nhận `{ "token": "...", "newPassword": "..." }`.
- Đổi hoặc đặt lại mật khẩu làm vô hiệu hóa refresh token và access token trước đó. Liên kết cũ cũng không còn hiệu lực khi mật khẩu đã đổi.
- Cấu hình `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `INVOICE_EMAIL_FROM` và `STOREFRONT_URL` ở môi trường backend. Đặt `STOREFRONT_URL` là URL frontend công khai khi triển khai. Việc gửi email lỗi được ghi nhận trong log mà không tiết lộ tài khoản cho người yêu cầu; kiểm tra cấu hình SMTP khi email không đến.
