# 📚 QuanLyBanSach — Website bán sách

Hệ thống bán sách trực tuyến gồm 2 phần chạy riêng:

- **`PythonAPI/`**: REST API viết bằng Flask, nối với SQL Server. Toàn bộ dữ liệu và quy tắc nghiệp vụ nằm ở đây: xác thực, phân quyền, tính tiền, tồn kho, đơn hàng.
- **`QuanLyBanSach/`**: website ASP.NET Core MVC, gồm trang cho khách hàng và khu quản trị `/Admin`. Website chỉ hiển thị giao diện và gọi API qua HTTP, không truy cập database trực tiếp.

```
Trình duyệt ──► ASP.NET Core MVC (localhost:5169) ──HTTP + JWT──► Flask API (localhost:5000) ──► SQL Server
```

---

## 📑 Mục lục
1. [Tính năng](#-tính-năng)
2. [Công nghệ](#-công-nghệ)
3. [Cài đặt & chạy](#️-cài-đặt--chạy)
4. [Phân quyền](#-phân-quyền)
5. [Các luồng xử lý](#-các-luồng-xử-lý)
6. [Cấu trúc thư mục](#-cấu-trúc-thư-mục)
7. [Danh sách API](#-danh-sách-api)

---

## 🚀 Tính năng

**Khách hàng**
- Xem, tìm kiếm và lọc sách theo danh mục, tác giả, khoảng giá; sắp xếp theo giá hoặc sách mới
- Xem chi tiết sách kèm danh sách sách liên quan
- Giỏ hàng và đặt hàng (giá, phí ship và tổng tiền đều do API tính)
- Đăng ký, đăng nhập, sửa thông tin cá nhân, đổi mật khẩu
- Xem lịch sử đơn hàng và chi tiết từng đơn

**Nhân viên & Admin** (khu `/Admin`)
- Dashboard: doanh thu theo tháng, top sách bán chạy, đơn hàng gần đây
- Quản lý sách, danh mục, tác giả, nhà xuất bản
- Quản lý đơn hàng và cập nhật trạng thái đơn
- Riêng Admin: quản lý tài khoản, quản lý khách hàng, reset mật khẩu

---

## 🛠 Công nghệ

| Phần | Công nghệ |
|---|---|
| API | Python 3, Flask, flask-cors, pyodbc, PyJWT, Werkzeug (hash mật khẩu) |
| Website | ASP.NET Core MVC (.NET 10), Razor View, Session, Newtonsoft.Json |
| Database | SQL Server (ODBC Driver 17 for SQL Server) |

---

## ⚙️ Cài đặt & chạy

### Yêu cầu
- SQL Server (bản Express cũng được) và [ODBC Driver 17 for SQL Server](https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server)
- Python 3.10 trở lên
- .NET 10 SDK, hoặc Visual Studio 2022 trở lên

### Bước 1: Clone
```bash
git clone https://github.com/kienduy05/Web_API2.git
cd Web_API2
```

### Bước 2: Tạo database
Mở [`PythonAPI/config/btl.sql`](PythonAPI/config/btl.sql) trong SQL Server Management Studio rồi chạy. Script sẽ tạo database `BTL_API`, các bảng và dữ liệu mẫu.

### Bước 3: Cấu hình kết nối
Đặt biến môi trường `DB_SERVER` theo tên instance SQL Server trên máy bạn, ví dụ `localhost` (instance mặc định) hoặc `localhost\SQLEXPRESS`. Nếu không đặt, giá trị mặc định là `localhost\NHDuc` (xem [`PythonAPI/config/db.py`](PythonAPI/config/db.py)).

### Bước 4: Chạy API
```bash
cd PythonAPI
pip install -r Requirements.txt

# Chỉ chạy 1 lần: nới cột Password và hash các mật khẩu cũ
python -m config.migrate_passwords

# Tên instance SQL Server + khóa dùng để ký JWT (chuỗi ngẫu nhiên, từ 32 ký tự trở lên)
# PowerShell:  $env:DB_SERVER = "localhost";  $env:JWT_SECRET = "chuoi-ngau-nhien-du-dai"
# bash:        export DB_SERVER="localhost" JWT_SECRET="chuoi-ngau-nhien-du-dai"

python app.py
```
API chạy tại `http://localhost:5000`.

| Biến môi trường | Mặc định | Ý nghĩa |
|---|---|---|
| `DB_SERVER` | `localhost\NHDuc` | Instance SQL Server |
| `DB_NAME` | `BTL_API` | Tên database |
| `JWT_SECRET` | sinh ngẫu nhiên mỗi lần chạy | Khóa ký token. Nếu không đặt, mỗi lần restart API mọi người phải đăng nhập lại |
| `JWT_EXPIRE_HOURS` | `8` | Thời hạn của token, tính bằng giờ |

### Bước 5: Chạy website
Mở một terminal khác (API ở bước 4 phải đang chạy):
```bash
cd QuanLyBanSach
dotnet run
```
Truy cập `http://localhost:5169`, hoặc nhấn F5 trong Visual Studio.

### Tài khoản mẫu

| Username | Mật khẩu | Quyền |
|---|---|---|
| `admin` | `123` | Admin |
| `nhanvien` | `123` | Nhân viên |
| `customer` | `123456` | Khách hàng |
| `customer2` | `123456` | Khách hàng |

---

## 🔐 Phân quyền

Quyền được lưu ở cột `Account.AccountType`:

| Giá trị | Quyền | Được làm |
|---|---|---|
| `0` | Admin | Tất cả |
| `1` | Nhân viên | Quản lý sách, danh mục, tác giả, NXB, đơn hàng; xem dashboard |
| `2` | Khách hàng | Chỉ thao tác trên dữ liệu **của chính mình**: hồ sơ, mật khẩu, đơn hàng, đặt hàng |
| (chưa đăng nhập) | Khách vãng lai | Xem và tìm sách, dùng giỏ hàng, đăng ký, đăng nhập |

Quyền được kiểm tra ở **2 lớp**:

1. **Website (MVC):** filter `[Authentication]` chặn người chưa đăng nhập và chỉ cho quyền `0`/`1` vào khu `/Admin`. Trong khu Admin, `AccountController` và `CustomerController` chỉ cho quyền `0`. Lớp này chỉ để điều hướng giao diện.
2. **API:** decorator `@require_auth(...)` kiểm tra JWT trên từng endpoint. Với khách hàng, API còn so `CustomerID`/`AccountID` trong token với dữ liệu được yêu cầu. **Đây mới là lớp bảo vệ thật**: dù ai gọi thẳng API bằng Postman hay sửa ID trên URL cũng không vượt qua được.

---

## 🔄 Các luồng xử lý

### 1. Luồng chung của một request

Mọi trang đều đi qua cùng một đường:

1. Trình duyệt gửi request tới **Controller** của website.
2. Controller gọi một lớp trong `Services/` (ví dụ `BookAPI`, `OrderAPI`).
3. Mọi Service dùng chung một `HttpClient` trong `Services/ApiClient.cs`. `AuthTokenHandler` của client này đọc JWT từ **Session** của người đang đăng nhập và gắn header `Authorization: Bearer <token>` vào request.
4. Flask nhận request. Decorator `@require_auth` trong `config/auth.py` giải mã và kiểm tra token (chữ ký, hạn dùng, quyền) rồi lưu thông tin người gọi vào `flask.g.user`.
5. Route truy vấn SQL Server và trả về JSON.
6. Controller đưa dữ liệu vào View (Razor) để hiển thị.

Nếu API trả `401` (token hết hạn hoặc không hợp lệ), handler xóa các thông tin đăng nhập khỏi session nhưng **giữ lại giỏ hàng**. Lần chuyển trang tiếp theo, người dùng sẽ được đưa về trang đăng nhập.

### 2. Đăng ký

1. Khách điền form ở trang `/Access/Login` (tab Đăng ký). Website kiểm tra dữ liệu: các trường bắt buộc, mật khẩu ≥ 6 ký tự, mật khẩu xác nhận phải khớp.
2. `AccessController.Register` gọi `POST /account/register`.
3. API kiểm tra lại độ dài mật khẩu, rồi kiểm tra trùng **username**, **số điện thoại**, **email**. Nếu trùng thì trả `400` kèm thông báo cụ thể.
4. API tạo bản ghi `Customer` (lấy `CustomerID` qua `OUTPUT INSERTED`), rồi tạo `Account` gắn với khách đó. Quyền luôn là `2` (khách hàng) và mật khẩu được **hash** trước khi lưu.
5. Website báo thành công và chuyển về trang đăng nhập.

### 3. Đăng nhập

```mermaid
sequenceDiagram
    participant B as Trình duyệt
    participant W as Website (AccessController)
    participant A as API (/account/login)
    participant D as SQL Server
    B->>W: POST username + mật khẩu
    W->>A: POST /account/login
    A->>D: SELECT tài khoản theo Username
    A->>A: So mật khẩu với hash (verify_password)
    alt Sai username hoặc mật khẩu
        A-->>W: 401
        W-->>B: "Sai tài khoản hoặc mật khẩu"
    else Đúng
        A->>D: (nếu mật khẩu cũ còn plain text) UPDATE sang dạng hash
        A-->>W: Thông tin tài khoản + Token (JWT)
        W->>W: Lưu Token, AccountID, AccountType, CustomerID... vào Session
        W->>A: GET /customer/getbyid (lấy tên khách, có gắn token)
        W-->>B: Admin/Nhân viên → /Admin, Khách → trang chủ
    end
```

Chi tiết:
- API tìm tài khoản theo **username**, sau đó mới so mật khẩu bằng Python. Mật khẩu không bao giờ nằm trong điều kiện SQL và không bao giờ bị trả ra ngoài.
- Nếu username không tồn tại, API vẫn chạy một phép hash giả để thời gian phản hồi giống trường hợp sai mật khẩu. Nhờ vậy không thể dò xem username nào tồn tại.
- Token chứa `sub` (AccountID), `role` (AccountType), `customer_id` và `exp` (hết hạn sau 8 giờ). Token được ký bằng `JWT_SECRET`.
- Session **không bị xóa** khi đăng nhập, nên giỏ hàng chọn từ trước vẫn còn.

**Đăng xuất** (`/Access/Logout`): xóa toàn bộ session, gồm cả token và giỏ hàng.

### 4. Xem, tìm kiếm và lọc sách

- Trang chủ gọi `GET /book/getall` (lấy 8 cuốn đầu) và `GET /book/getbyid/1` (sách nổi bật).
- Trang `/Book`:
  - Nếu có từ khóa thì gọi `GET /book/search?keyword=`.
  - Nếu không thì gọi `GET /book/filter`, kèm các tham số danh mục, tác giả, `minPrice`, `maxPrice` và `sort` (`price_asc`, `price_desc`, `newest`).
  - Kết quả được **phân trang ở website**, 9 cuốn mỗi trang. API trả toàn bộ danh sách.
- Trang chi tiết sách gọi `GET /book/getbyid/<id>` và `GET /book/related/<categoryId>/<bookId>` để lấy sách cùng danh mục.
- Các endpoint này là **công khai**, không cần đăng nhập.
- `BookAPI.GetById` có **cache trong bộ nhớ 5 phút** cho từng sách. Cache bị xóa khi sửa hoặc xóa sách, và khi đặt hàng thành công vì tồn kho đã thay đổi.

### 5. Giỏ hàng

Giỏ hàng lưu trong **Session** của website (key `Cart`), dạng danh sách `{ BookId, Quantity }`. Giỏ hàng không lưu vào database và không cần đăng nhập.

- **Thêm vào giỏ** (`POST /Cart/AddToCart`): kiểm tra số lượng > 0, sách tồn tại, và *số lượng đã có trong giỏ + số lượng thêm* không vượt tồn kho. Nếu sách đã có trong giỏ thì cộng dồn số lượng.
- **Cập nhật số lượng** (`POST /Cart/UpdateQuantity/<id>`): kiểm tra tương tự với số lượng mới.
- **Xem giỏ** (`/Cart`): lấy giá và tên của từng sách qua `BookAPI.GetById` để hiển thị. Tạm tính và phí ship 50.000đ ở đây **chỉ để hiển thị**.

> Kiểm tra tồn kho ở giỏ hàng chỉ để báo sớm cho người dùng. Lần kiểm tra quyết định là lúc đặt hàng (luồng 6), vì giữa hai thời điểm này người khác có thể đã mua hết.

### 6. Đặt hàng (Checkout)

Đây là luồng quan trọng nhất. **Mọi con số liên quan đến tiền đều do API tính**, và mọi thao tác nằm trong **một transaction**.

```mermaid
sequenceDiagram
    participant B as Trình duyệt
    participant W as Website (CheckoutController)
    participant A as API (/orders/checkout)
    participant D as SQL Server
    B->>W: /Checkout (chưa đăng nhập → /Access/Login)
    W-->>B: Trang xác nhận: giỏ hàng + tạm tính
    B->>W: POST /Checkout/CreateOrder (tên, SĐT, địa chỉ người nhận)
    W->>A: POST /orders/checkout { Receiver..., Items: [BookID, Quantity] }
    A->>A: Kiểm tra JWT, lấy CustomerID từ token
    A->>D: BEGIN (transaction)
    loop Mỗi sách (theo thứ tự BookID)
        A->>D: UPDATE Book SET BookQuantity -= SL<br/>OUTPUT giá ... WHERE đang bán AND đủ hàng
        alt Không cập nhật được dòng nào
            A->>D: ROLLBACK
            A-->>W: 409 "Sách X chỉ còn N cuốn"
            W-->>B: Báo lỗi, giỏ hàng giữ nguyên
        end
    end
    A->>A: Tổng = Σ(giá trong DB × SL) + 50.000đ ship
    A->>D: INSERT Orders (trạng thái 0, ngày = GETDATE())
    A->>D: INSERT OrderDetail (giá tại thời điểm mua)
    A->>D: COMMIT
    A-->>W: OrderID, SubTotal, Shipping, Total
    W->>W: Xóa giỏ hàng trong Session, xóa cache sách
    W-->>B: "Đặt hàng thành công, mã đơn #..."
```

Các quy tắc API áp dụng:

| Quy tắc | Cách làm |
|---|---|
| Client không thể sửa giá | Client chỉ gửi `BookID` + `Quantity`. Mọi trường như `Total` hay `OrderTotalAmount` client gửi kèm đều bị bỏ qua |
| Không đặt đơn hộ người khác | `CustomerID` lấy từ JWT, không lấy từ request |
| Không bán quá tồn kho | Trừ kho bằng một câu `UPDATE ... WHERE BookQuantity >= SL`. Hai người đặt cùng lúc cũng không làm tồn kho âm |
| Không bán sách ngừng kinh doanh | Câu `UPDATE` trên có thêm điều kiện `BookStatus = 1` |
| Không để dữ liệu dở dang | Nếu bất kỳ bước nào lỗi thì `ROLLBACK` toàn bộ: không tạo đơn và không trừ kho cuốn nào |
| Tránh deadlock | Các sách được xử lý theo thứ tự `BookID` tăng dần |
| Validate dữ liệu | Các dòng trùng `BookID` được gộp lại; số lượng phải > 0 và ≤ 1000; tối đa 50 đầu sách mỗi đơn; thông tin người nhận không được rỗng và không vượt độ dài cột |
| Lưu giá lịch sử | `OrderDetail.UnitPrice` lưu giá **tại lúc mua**, nên sau này đổi giá sách cũng không ảnh hưởng đơn cũ |

Mã lỗi: `400` dữ liệu sai · `401` chưa đăng nhập · `403` tài khoản không gắn với khách hàng (Admin/Nhân viên không đặt hàng được) · `409` hết hàng, ngừng bán hoặc sách không tồn tại.

### 7. Xử lý đơn hàng (Nhân viên/Admin)

Trạng thái đơn hàng (`Orders.OrderStatus`):

| Giá trị | Trạng thái |
|---|---|
| `0` | Đang chuẩn bị (mặc định khi khách vừa đặt) |
| `1` | Đang giao |
| `2` | Đã giao: chỉ đơn ở trạng thái này mới được tính vào doanh thu |
| `3` | Đã huỷ |

- Trang `/Admin/Order` liệt kê đơn hàng. Có thể tìm theo mã đơn, tên khách hoặc SĐT (`/orders/search`), lọc theo tháng/năm (`/orders/searchbymonthyear`) và theo trạng thái (`/orders/filterbystatus/<status>`).
- Xem chi tiết đơn: `/orders/getbyid/<id>` và `/orderdetail/getbyorderid/<id>`.
- Đổi trạng thái: `PUT /orders/updatestatus`.

> ⚠️ Khi chuyển đơn sang **Đã huỷ (3)**, hệ thống hiện **không tự cộng lại tồn kho**. Nhân viên phải tự sửa số lượng sách nếu cần.

### 8. Trang cá nhân của khách hàng

- `/User`: gọi `GET /user/dashboard/<customerId>` để lấy thông tin khách, danh sách đơn (mới nhất trước) và **tổng chi tiêu**. Tổng chi tiêu chỉ cộng các đơn ở trạng thái *Đã giao*.
- `/User/Edit`: gọi `PUT /user/update/<customerId>` để sửa tên, SĐT, email, địa chỉ. Tên mới được cập nhật luôn vào session.
- `/User/OrderDetail/<id>`: gọi `GET /user/order-detail/<orderId>`. API kiểm tra đơn có thuộc khách đang đăng nhập không; nếu không thì trả `403`.

Với mọi endpoint `/user/*`, API so `customer_id` hoặc `account_id` trong token với ID trên URL, nên khách không thể xem hay sửa dữ liệu của người khác.

### 9. Mật khẩu

| Thao tác | Ai làm | Endpoint | Ghi chú |
|---|---|---|---|
| Đổi mật khẩu | Khách (`/User/ChangePassword`) | `PUT /user/change-password/<accountId>` | Chỉ đổi được tài khoản của chính mình |
| Đổi mật khẩu | Admin/Nhân viên (`/Admin/ChangePassword`) | `PUT /account/change-password/<accountId>` | Như trên |
| Reset mật khẩu | Admin (`/Admin/Account`) | `PUT /account/reset-password/<id>` | Đặt lại về `123456` |

Luồng đổi mật khẩu:
1. Website kiểm tra mật khẩu mới ≥ 6 ký tự và khớp với ô xác nhận.
2. API kiểm tra token có đúng là chủ tài khoản không. Nếu không thì trả `403`.
3. API so **mật khẩu cũ** với hash trong DB; sai thì trả `400`.
4. API hash mật khẩu mới rồi lưu.

**Cách lưu mật khẩu** (`config/security.py`):
- Dùng `werkzeug.security.generate_password_hash` (thuật toán scrypt, có salt ngẫu nhiên). Chuỗi hash dài khoảng 160 ký tự, nên cột `Password` là `VARCHAR(255)`.
- Database cũ còn mật khẩu dạng plain text vẫn đăng nhập được. Ngay lần đăng nhập đúng đầu tiên, API tự hash lại mật khẩu đó. Hoặc có thể hash tất cả cùng lúc bằng `python -m config.migrate_passwords`.

### 10. Quản lý danh mục sách (Nhân viên/Admin)

- **Sách** (`/Admin/Book`): trang này dùng `GET /book/getall-with-meta` để lấy sách cùng danh sách danh mục, tác giả, NXB trong một lần gọi (dùng cho dropdown). Thêm, sửa, xóa sách qua `/book/add`, `/book/update`, `/book/delete/<id>`. `BookStatus`: `1` = đang bán, `0` = ngừng bán (sách ngừng bán không đặt hàng được). Không xóa được sách đã có trong đơn hàng, vì bị ràng buộc khóa ngoại.
- **Danh mục, tác giả, NXB:** CRUD qua `/bookcategory/*`, `/author/*`, `/publisher/*`.

### 11. Quản lý tài khoản và khách hàng (chỉ Admin)

- `/Admin/Account`: xem tài khoản kèm tên khách (`/account/getall-with-customer`) và lọc theo quyền.
  - **Tạo tài khoản:** kiểm tra trùng username (`/account/check-username/<username>`). Có thể gắn tài khoản với một khách chưa có tài khoản (`/account/get-customer-no-account`). Mật khẩu được hash khi lưu.
  - Xóa tài khoản và reset mật khẩu.
- `/Admin/Customer`: CRUD khách hàng. Khi thêm, hệ thống kiểm tra trùng SĐT (`/customer/check-phone`) và email (`/customer/check-email`).

### 12. Dashboard

`/Admin` gọi `GET /dashboard/full`, API trả về trong một lần:
- **Tổng quan:** số sách, số khách, số đơn *đã giao*, tổng doanh thu (chỉ tính đơn trạng thái `2`).
- **Doanh thu theo tháng** (để vẽ biểu đồ).
- **Top 5 sách bán chạy** theo tổng số lượng trong `OrderDetail`.
- **5 đơn hàng mới nhất.**

---

## 📁 Cấu trúc thư mục

```
PythonAPI/
├── app.py                    # Khởi động Flask, đăng ký các blueprint
├── Requirements.txt
├── config/
│   ├── db.py                 # Kết nối SQL Server
│   ├── auth.py               # Tạo JWT + decorator @require_auth(...) + kiểm tra chủ sở hữu
│   ├── security.py           # Hash / kiểm tra mật khẩu
│   ├── migrate_passwords.py  # Script chuyển mật khẩu cũ sang hash (chạy 1 lần)
│   └── btl.sql               # Tạo database + dữ liệu mẫu
└── routes/                   # Mỗi file một nhóm endpoint: api_book.py, api_orders.py, ...

QuanLyBanSach/
├── Program.cs                # Cấu hình Session, HttpClient, routing
├── Controllers/              # Trang khách: Home, Book, Cart, Checkout, User, Access (đăng nhập)
├── Areas/Admin/              # Khu quản trị (Controllers + Views)
├── Services/                 # Các lớp gọi API; ApiClient.cs gắn JWT vào request
├── Models/                   # Model, ViewModel, filter [Authentication]
├── Views/
└── wwwroot/                  # CSS, JS, ảnh
```

---

## 📡 Danh sách API

Base URL: `http://localhost:5000`. Các endpoint cần đăng nhập phải gửi header `Authorization: Bearer <token>`.

**Quyền:** 🌐 công khai · 👤 đã đăng nhập (khách chỉ truy cập được dữ liệu của mình) · 🛠 Nhân viên + Admin · 🔑 chỉ Admin

### Tài khoản
| Method | Endpoint | Quyền |
|---|---|---|
| POST | `/account/login` | 🌐 trả thông tin tài khoản + `Token` |
| POST | `/account/register` | 🌐 tạo khách hàng + tài khoản |
| PUT | `/account/change-password/<id>` | 👤 chỉ tài khoản của mình |
| GET | `/account/getall`, `/account/getall-with-customer`, `/account/get-customer-no-account` | 🔑 |
| GET | `/account/check-username/<username>` | 🔑 |
| POST / PUT / DELETE | `/account/add`, `/account/update`, `/account/delete/<id>` | 🔑 |
| PUT | `/account/reset-password/<id>` | 🔑 đặt lại về `123456` |

### Sách & danh mục
| Method | Endpoint | Quyền |
|---|---|---|
| GET | `/book/getall`, `/book/getbyid/<id>` | 🌐 |
| GET | `/book/search?keyword=` | 🌐 |
| GET | `/book/filter?categoryId=&authorId=&minPrice=&maxPrice=&sort=` | 🌐 |
| GET | `/book/related/<categoryId>/<bookId>` | 🌐 |
| GET | `/book/getall-with-meta` | 🛠 |
| POST / PUT / DELETE | `/book/add`, `/book/update`, `/book/delete/<id>` | 🛠 |
| GET | `/bookcategory/getall`, `/author/getall`, `/publisher/getall` (và `/getbyid/<id>`, `/publisher/search`) | 🌐 |
| POST / PUT / DELETE | thêm / sửa / xóa trong `/bookcategory/*`, `/author/*`, `/publisher/*` | 🛠 |

### Đơn hàng
| Method | Endpoint | Quyền |
|---|---|---|
| POST | `/orders/checkout` | 👤 đặt hàng (xem luồng 6) |
| GET | `/orders/getbycustomerid/<customerId>` | 👤 |
| GET | `/orderdetail/getbyorderid/<orderId>` | 👤 |
| GET | `/orders/getall`, `/orders/getbyid/<id>`, `/orders/search`, `/orders/searchbymonthyear`, `/orders/filterbystatus/<status>` | 🛠 |
| POST / PUT / DELETE | `/orders/add`, `/orders/update`, `/orders/updatestatus`, `/orders/delete/<id>` | 🛠 |
| GET / POST / PUT / DELETE | `/orderdetail/getall`, `/getbyid/<id>`, `/add`, `/update`, `/delete/<id>` | 🛠 |

Ví dụ đặt hàng:
```json
POST /orders/checkout
{
  "ReceiverName": "Nguyễn Văn A",
  "ReceiverPhone": "0900000000",
  "ReceiverAddress": "Hà Nội",
  "Items": [ { "BookID": 1, "Quantity": 2 }, { "BookID": 2, "Quantity": 1 } ]
}
```
Kết quả `200`:
```json
{ "success": true, "mess": "Đặt hàng thành công", "OrderID": 15, "SubTotal": 430000, "Shipping": 50000, "Total": 480000 }
```

### Khách hàng, trang cá nhân & dashboard
| Method | Endpoint | Quyền |
|---|---|---|
| GET | `/user/dashboard/<customerId>` | 👤 hồ sơ, đơn hàng, tổng chi tiêu |
| PUT | `/user/update/<customerId>` | 👤 |
| PUT | `/user/change-password/<accountId>` | 👤 |
| GET | `/user/order-detail/<orderId>` | 👤 |
| GET | `/customer/getbyid/<id>` | 👤 của mình (Nhân viên/Admin xem được tất cả) |
| GET / POST / PUT / DELETE | `/customer/getall`, `/search`, `/check-email/<email>`, `/check-phone/<phone>`, `/add`, `/update`, `/delete/<id>` | 🔑 |
| GET | `/dashboard/full` | 🛠 |

### Mã trạng thái HTTP
| Mã | Ý nghĩa |
|---|---|
| `400` | Dữ liệu gửi lên không hợp lệ |
| `401` | Thiếu, sai hoặc hết hạn token; hoặc sai tài khoản/mật khẩu |
| `403` | Đã đăng nhập nhưng không có quyền (sai vai trò, hoặc truy cập dữ liệu của người khác) |
| `404` | Không tìm thấy |
| `409` | Xung đột khi đặt hàng: hết hàng, ngừng bán |
| `500` | Lỗi server hoặc database |
