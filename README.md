# INT1405 — Hệ thống Phân tán | Bài tập Chương 3 (Lecture 03)

---

## (A) Thông tin hành chính

- **Trường / Khoa**: Khoa Công nghệ Thông tin 2, Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh (PTITHCM)
- **Môn học phần**: `INT1405` — Hệ thống Phân tán
- **Thông tin sinh viên**:
  - **Mã sinh viên**: `N23DCCN178`
  - **Họ và tên**: Nguyễn Trọng Nhân
  - **Email do trường cung cấp**: `n23dccn178@student.ptithcm.edu.vn` *(cung cấp theo quy định vì tài khoản GitHub tạo repository sử dụng email cá nhân)*
- **Đường dẫn Git Repository**: `https://github.com/nhannguyen2005/Lecture-03`

---

## (B) Thông tin bài tập

### 1. Mô tả bài tập (Chương 3 — Lecture 03)

- **Chủ đề**: `Logical Clock Simulator`
- **Lĩnh vực / Công nghệ**: `Python 3, Java, or Go (Threads + Queues)`
- **Yêu cầu đề bài**:
  > 3 concurrent thread processes (`P0`, `P1`, `P2`) communicating via thread-safe queues with Lamport & Vector clocks.
- **Sản phẩm yêu cầu**:
  > Executable source code, event execution log showing Lamport/Vector updates & conflicts.
- **Tiêu chí đánh giá (Rubric)**:
  - **Lamport Clock Update Mechanics (25%)**: Correct `max()` and increment handling on local, send, and receive events.
  - **Vector Clock Merge Logic (35%)**: Correct component-wise `max` merge across size-3 integer arrays.
  - **Concurrency Conflict Detection (20%)**: Accurate evaluation of vector concurrency operator (`||`) and conflict logging.
  - **Code Quality & Logging Transparency (20%)**: Clean multi-threaded synchronization and detailed output traces.

---

### 2. Kiến trúc & Cơ chế đồng hồ logic

```mermaid
sequenceDiagram
    participant P0 as Thread P0
    participant P1 as Thread P1
    participant P2 as Thread P2

    Note over P0: e1 LOCAL write(x=10) L=1 V=[1,0,0]
    Note over P2: e1 LOCAL write(x=99) L=1 V=[0,0,1] (CONCURRENT || P0.e1)
    P0->>P1: e2 SEND sync(x=10) [L=2, V=[2,0,0]]
    Note over P1: e1 RECV -> L=max(0,2)+1=3, V=[2,1,0]
    Note over P1: e2 LOCAL update(x=20) L=4 V=[2,2,0]
    P1->>P2: e3 SEND sync(x=20) [L=5, V=[2,3,0]]
    P1->>P0: e4 SEND ack(x=20) [L=6, V=[2,4,0]]
    Note over P2: e2 RECV -> V=max([0,0,1],[2,3,0])+e2=[2,3,2]
    Note over P0: e3 RECV -> V=max([2,0,0],[2,4,0])+e0=[3,4,0]
```

- **Lamport Clock**: $L \leftarrow L + 1$ cho sự kiện cục bộ/gửi; $L \leftarrow \max(L_{\text{local}}, L_{\text{msg}}) + 1$ khi nhận tin nhắn.
- **Vector Clock (mảng 3 phần tử `[P0, P1, P2]`)**: tăng thành phần riêng $V_i[i] \leftarrow V_i[i] + 1$ trên cục bộ/gửi; khi nhận thì gộp theo từng thành phần $V_i[k] \leftarrow \max(V_i[k], V_{\text{msg}}[k])$ với mọi $k \in \{0,1,2\}$ rồi tăng $V_i[i]$.
- **Phát hiện xung đột đồng thời (`||`)**: Hai sự kiện $a, b$ xảy ra đồng thời ($V_a \parallel V_b$) khi và chỉ khi $\neg(V_a < V_b) \land \neg(V_b < V_a)$ và $V_a \ne V_b$. Chương trình chỉ rõ những cặp mà đồng hồ Lamport có $L(a) < L(b)$ nhưng Vector Clock chứng minh là đồng thời (`||`).

---

### 3. Cấu trúc mã nguồn

| Tệp | Mô tả |
|---|---|
| `clocks.py` | Cài đặt `LamportClock`, `VectorClock` (kích thước 3) và toán tử `happens_before` (`->`), `is_concurrent` (`||`). |
| `simulator.py` | Mô phỏng 3 luồng đồng thời (`threading.Thread`) giao tiếp qua `queue.Queue` an toàn đa luồng, đồng bộ khởi chạy bằng `threading.Barrier` và ghi log an toàn bằng `threading.Lock`. |
| `main.py` | Chạy mô phỏng, in bảng log sự kiện, liệt kê toàn bộ cặp xung đột đồng thời (`||`) và kiểm tra quan hệ nhân quả. |
| `test_clocks.py` | Bộ kiểm thử tự động `unittest` (3 test cases). |
| `screenshots/run-demo.png` | Ảnh chụp màn hình kết quả chạy thực tế. |

---

### 4. Hướng dẫn cài đặt và chạy chương trình

#### Yêu cầu môi trường
- **Python `>= 3.10`** (đã kiểm thử trên **Python 3.13.9**), **không cần thư viện ngoài**.

#### Các bước thực thi
```bash
# 1. Clone repository
git clone https://github.com/nhannguyen2005/Lecture-03.git
cd Lecture-03

# 2. Chạy trình mô phỏng 3 tiến trình đa luồng
python main.py

# 3. Chạy bộ kiểm thử tự động
python -m unittest discover -v
```

---

### 5. Ảnh chụp màn hình minh chứng chương trình đã chạy

![Lecture 03 Demo & Test Output](screenshots/run-demo.png)

