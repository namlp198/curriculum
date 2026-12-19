# 11. Toán rời rạc và thuật toán — Hiểu sâu qua thế giới thực (Hệ thống nhúng, Robot tự hành & AI Engineering)

> **Tài liệu đồng hành cùng:** [11-toan-roi-rac-thuat-toan.md](../11-toan-roi-rac-thuat-toan.md) (bản tóm tắt công thức để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một robot tự hành và vi điều khiển STM32 bên trong nó**: dưới tầng nhúng (MCU), CPU đang bật/tắt bit thanh ghi, đếm thời gian bằng bộ đếm 32-bit, nhận gói CAN/UART qua Ring Buffer, kiểm tra lỗi đường truyền bằng CRC và lập lịch các tác vụ điều khiển động cơ đúng hạn từng mili-giây; còn trên tầng máy tính trung tâm (Jetson/ROS 2), robot dùng k-d tree khớp 100.000 điểm LiDAR và chạy A* tìm đường ngắn nhất qua nhà kho. Mọi định lý toán rời rạc trong tài liệu này đều đang chạy thật từng micro-giây trong hệ thống đó.

---

## 1. Logic và đại số Boole: Khi một biểu thức logic quyết định ngắt khẩn cấp

Trong phần cứng số và firmware an toàn (safety-critical), các phép toán AND ($\cdot$), OR ($+$), NOT ($\neg$) và XOR ($\oplus$) không chỉ nằm trong câu lệnh `if` mà được khắc thẳng thành cổng logic bằng transistor.

### 1.1. Luật De Morgan — Tránh bẫy điều kiện dừng khẩn cấp
$$\neg(A \cdot B) = \neg A + \neg B, \qquad \neg(A + B) = \neg A \cdot \neg B$$
- **Tình huống thực tế trên Robot:** Robot chỉ được phép chạy khi *(pin đủ $A$ **VÀ** không có vật cản $B$)*. Vậy khi nào robot phải dừng? Phủ định của $(A \cdot B)$ là $\neg A + \neg B$: dừng nếu *(hết pin **HOẶC** có vật cản)*. Nhầm `&&` thành `||` khi phủ định điều kiện là một trong những lỗi firmware nguy hiểm nhất!
- **Tối ưu phần cứng (Luật phân phối & hấp thụ):** Biểu thức $A + AB = A$ giúp mạch số loại bỏ hẳn một cổng AND và một cổng OR thừa — tiết kiệm transistor, giảm độ trễ lan truyền và tiết kiệm điện năng.

### 1.2. Phép XOR ($\oplus$) — "Công tắc đảo chọn lọc & Phát hiện thay đổi"
$$A \oplus A = 0, \qquad A \oplus B \oplus B = A$$
- **Bản chất:** XOR trả về `1` khi hai bit **khác nhau**, `0` khi giống nhau.
- **Ba ứng dụng cực mạnh trong kỹ thuật:**
  1. **Phát hiện nút nhấn / chân GPIO vừa đổi trạng thái:** Lưu `prev_state`, lấy `changed = curr ^ prev` — bit nào bằng `1` chính là chân cảm biến vừa thay đổi!
  2. **Kiểm tra chẵn lẻ (Parity) và tính CRC:** Phép cộng không nhớ trên trường nhị phân $\mathbb{F}_2$ chính là XOR (Mục 6).
  3. **Khôi phục dữ liệu (RAID 5 / Mã hóa luồng):** Nếu có dữ liệu $A$ và khóa $B$, gửi $C = A \oplus B$; bên nhận XOR lại với $B$ sẽ thu lại đúng $C \oplus B = A$.

### 1.3. Kéo theo ($p \Rightarrow q$) và cái bẫy nhầm lẫn chiều ngược lại
- $p \Rightarrow q$ tương đương tuyệt đối với **mệnh đề phản đảo $\neg q \Rightarrow \neg p$**, nhưng **KHÔNG** tương đương $q \Rightarrow p$.
- **Ví dụ gỡ lỗi (Debugging):** *"Nếu cảm biến LiDAR mất nguồn ($p$), thì node ROS báo timeout ($q$)"*.
  - Phản đảo đúng: Nếu node ROS không báo timeout ($\neg q$), chắc chắn LiDAR đang có nguồn ($\neg p$).
  - Suy luận sai ($q \Rightarrow p$): Thấy node báo timeout ($q$) liền kết luận LiDAR mất nguồn ($p$) — sai, vì có thể dây Ethernet bị lỏng hoặc firewall chặn gói tin!

---

## 2. Số nhị phân, bù hai và thao tác bit: Ngôn ngữ bản địa của vi điều khiển

![Vòng tròn số bù hai 4 bit](../images/di-twos.svg)

### 2.1. Tại sao mọi máy tính đều dùng Bù hai (Two's Complement)?
Nhìn vòng tròn bù hai 4-bit ở trên (`-8` đến `+7`):
- Số âm $-x$ được biểu diễn bằng đảo bit rồi cộng 1 ($\sim x + 1$).
- **Phép màu phần cứng:** Phép trừ $5 - 3$ biến thành phép cộng $5 + (-3)$ trên **cùng một mạch cộng duy nhất**, không cần mạch trừ riêng và không có hai số `0` (`+0` và `-0`).
- **Điểm cần nhớ:** Dải số bù hai $n$-bit luôn bất đối xứng $[-2^{n-1},\; 2^{n-1}-1]$ (ví dụ `int16_t`: $-32\,768$ đến $+32\,767$). Lấy trị tuyệt đối `abs(-32768)` trên `int16_t` sẽ **bị tràn số** quay lại thành $-32\,768$!

![Thanh ghi phần cứng MCU 32-bit và tràn bộ đếm SysTick](images/da-real-bitwise-reg.svg)

### 2.2. Thao tác bit trên thanh ghi phần cứng (Nhìn Panel 1 hình trên)
Trên STM32 hay ESP32, một thanh ghi 32-bit chứa hàng chục công tắc phần cứng xếp cạnh nhau. Bạn **không thể** gán trực tiếp cả thanh ghi vì sẽ ghi đè làm hỏng cấu hình của các bit khác:
- **Bật bit $n$:** `reg |= (1u << n)` (OR với 1 luôn ra 1, OR với 0 giữ nguyên).
- **Xóa bit $n$:** `reg &= ~(1u << n)` (AND với 0 luôn ra 0, AND với 1 giữ nguyên).
- **Đảo bit $n$:** `reg ^= (1u << n)` (nhấp nháy LED trạng thái trong 1 chu kỳ máy).
- **Cắt trường rộng $w$ bit tại vị trí $n$:** `(reg >> n) & ((1u << w) - 1u)` — dịch phải $n$ bit rồi dùng mặt nạ $w$ số `1` để lọc sạch các bit thừa.
- **Kiểm tra lũy thừa của 2:** `x && !(x & (x - 1))` — vì lũy thừa của 2 chỉ có đúng một bit `1` (ví dụ `1000`), trừ 1 thành `0111`, AND lại ra `0`. Dùng để kiểm tra kích thước Ring Buffer!
- **Làm tròn lên bội của $2^k$ (Alignment):** `(x + (1u << k) - 1) & ~((1u << k) - 1)` — bắt buộc khi cấp phát bộ đệm DMA căn lề 4 byte hoặc cache line 32/64 byte.

### 2.3. Tràn bộ đếm thời gian 32-bit (Nhìn Panel 2 hình trên)
Bộ đếm `HAL_GetTick()` (1 kHz, tăng 1 mỗi mili-giây) dùng kiểu `uint32_t` có giá trị tối đa $2^{32}-1 \approx 4{,}29 \times 10^9$ ms $\approx \mathbf{49{,}7\text{ ngày}}$.
- Một con robot chạy kho liên tục đúng đến ngày thứ 50: `start = 0xFFFFFFF0`, sau 32 ms `now` tràn vòng qua `0` thành `0x00000010`.
- Nếu code viết `if (now > start + 20)` → phép so sánh sai hoàn toàn, robot treo cứng hoặc đóng băng watchdog!
- Nhờ tính chất số học mô-đun $2^{32}$ của kiểu không dấu, phép trừ `(uint32_t)(now - start)` luôn cho ra đúng `0x00000020` = **32 ms** bất chấp tràn vòng!

### 2.4. Số dấu phẩy tĩnh (Fixed-Point `Qm.n`) trên MCU không có FPU
Trên vi điều khiển rẻ tiền (Cortex-M0) không có khối tính số thực (FPU), phép nhân `float` tốn hàng trăm chu kỳ CPU. Kỹ sư dùng **Fixed-Point `Qm.n`** (ví dụ `Q15`: 15 bit phần lẻ, giá trị thật = số nguyên $\times 2^{-15}$):
- Cộng hai số `Q15` chỉ là phép cộng nguyên 1 chu kỳ!
- Nhân `Qa.b` với `Qc.d` cho ra kết quả có $b + d$ bit phần lẻ → chỉ cần dịch phải `>> b` để quay lại định dạng gốc. Tốc độ tính bộ lọc PID / FOC động cơ tăng gấp **10–50 lần**!

---

## 3. Độ phức tạp và Cấu trúc dữ liệu: Chọn sai cấu trúc, robot mất thời gian thực

![Tốc độ tăng của các lớp độ phức tạp](../images/di-growth.svg)

Hãy quy đổi Big-O sang thời gian thật trên CPU chạy ở 100 triệu phép tính/giây khi xử lý $n = 100\,000$ điểm LiDAR:
- **$O(1)$ / $O(\log n)$ ($\approx 17$ bước):** Chưa tới **1 micro-giây**.
- **$O(n)$ ($100\,000$ bước):** Khoảng **1 mili-giây**.
- **$O(n \log n)$ ($\approx 1{,}7 \times 10^6$ bước):** Khoảng **17 mili-giây** (vẫn kịp khung hình 30 FPS).
- **$O(n^2)$ ($10^{10}$ bước):** Mất **100 giây** — hệ thống treo hoàn toàn!

![Ring Buffer cho ISR/Task và k-d Tree cho LiDAR 3D](images/da-real-ringbuf-kdtree.svg)

### 3.1. Bảy cấu trúc dữ liệu cốt lõi và nơi dùng trong thực chiến
- **Mảng (Array):** Truy cập theo chỉ số $O(1)$ và các phần tử nằm liền kề nhau trong RAM → **cực kỳ thân thiện với CPU cache**. Với $n$ nhỏ (ví dụ $< 50$ vật thể theo dõi), duyệt tuyến tính mảng $O(n)$ thường **nhanh hơn** tra bảng băm hay cây cân bằng vì không bị cache miss!
- **Mảng đã sắp xếp:** Tìm nhị phân $O(\log n)$ — hoàn hảo cho bảng tra cứu tĩnh (LUT) trong Flash của MCU (ví dụ tra nhiệt độ từ điện áp thermistor NTC).
- **Ring Buffer (Nhìn Panel 1 hình trên):** Cấu trúc sống còn của mọi firmware nhúng. Khi ngắt UART/CAN (ISR) đến từng micro-giây, ISR ghi vào `head` trong $O(1)$ và Task nền đọc ra từ `tail` trong $O(1)$ — **tuyệt đối không gọi `malloc`/`free`** (tránh phân mảnh bộ nhớ và treo hệ thống sau nhiều ngày chạy). Chọn kích thước $N = 2^k$ giúp quay vòng bằng phép AND `(idx + 1) & (N - 1)` thay vì phép chia lấy dư `%` chậm chạp.
- **Bảng băm (Hash Table):** Tìm/chèn/xóa $O(1)$ trung bình — dùng trong cache, từ điển Python, đếm tần suất. Tránh dùng trong vòng điều khiển cứng thời gian thực vì trường hợp xấu nhất khi va chạm hoặc rehash tốn $O(n)$.
- **Cây cân bằng (Red-Black / AVL — `std::map`):** Đảm bảo $O(\log n)$ ngay cả trường hợp xấu nhất và luôn giữ dữ liệu có thứ tự (dùng cho bảng định tuyến, quản lý timer).
- **Heap nhị phân (Priority Queue):** Lấy phần tử nhỏ nhất $O(1)$, cập nhật $O(\log n)$ — trái tim của thuật toán Dijkstra, A* và hàng đợi tác vụ ưu tiên trong RTOS.
- **k-d Tree (Nhìn Panel 2 hình trên):** Chia đôi không gian 2D/3D luân phiên theo trục X, Y, Z. Trong thuật toán **ICP (Iterative Closest Point)** ghép bản đồ LiDAR, tìm điểm gần nhất trong 100.000 điểm giảm từ 100.000 bước xuống còn ~17 bước (**nhanh hơn 5.000 lần**)! *(Lưu ý: Khi số chiều lớn như vector embedding 1536 chiều trong RAG/AI, lời nguyền chiều cao làm k-d tree thoái hóa về $O(n)$ → phải chuyển sang đồ thị lân cận gần đúng như HNSW).*

### 3.2. Định lý Master: Đoán ngay tốc độ thuật toán chia để trị
Với $T(n) = a T(n/b) + \Theta(n^d)$ (chia bài toán thành $a$ bài toán con cỡ $n/b$, tốn $\Theta(n^d)$ để chia và gộp):
- **$d > \log_b a$:** Chi phí dồn ở nút gốc (bước gộp tốn nhất) → $\Theta(n^d)$.
- **$d = \log_b a$:** Chi phí chia đều ở mọi tầng cây đệ quy → $\Theta(n^d \log n)$. Đây là trường hợp của **Merge Sort** và **FFT** ($2T(n/2) + n \Rightarrow \Theta(n\log n)$), giúp xử lý phổ âm thanh/rung động thời gian thực thay vì $O(n^2)$!
- **$d < \log_b a$:** Số bài toán con bùng nổ ở tầng lá → $\Theta(n^{\log_b a})$ (ví dụ nhân số lớn Karatsuba giảm từ $n^2$ xuống $n^{\log_2 3} \approx n^{1{,}585}$).

---

## 4. Đồ thị và tìm đường: Bộ não dẫn đường của Robot Nav2 & Mạng Internet

![Dijkstra và A* trên cùng bản đồ](../images/di-astar.svg)

### 4.1. Sáu thuật toán đồ thị kinh điển và ứng dụng thật
| Thuật toán | Khi nào dùng? | Thực tế đang chạy ở đâu? |
|---|---|---|
| **BFS** $O(V+E)$ | Mọi cạnh cùng trọng số (bằng 1) | Tìm đường ít bước nhất trên mê cung lưới đồng nhất, loang ảnh (flood fill). |
| **DFS** $O(V+E)$ | Khám phá sâu, kiểm tra cấu trúc | **Sắp xếp topo** (thứ tự tính đồ thị tính toán PyTorch/ONNX, thứ tự build CMake), phát hiện chu trình deadlock. |
| **Dijkstra** $O((V+E)\log V)$ | Trọng số cạnh không âm | Giao thức định tuyến mạng **OSPF**, lập kế hoạch toàn cục **NavFn** trong ROS 2 khi cần biết khoảng cách từ đích tới mọi ô. |
| **A\*** | Cần đường ngắn nhất tới **1 đích cụ thể**, có hàm ước lượng $h(n)$ | Bộ lập đường chuẩn của robot di động (Nav2 Smac Planner) và game AI. |
| **Bellman–Ford** $O(VE)$ | Có cạnh trọng số âm (không chu trình âm) | Định tuyến distance-vector (RIP), phát hiện chu trình âm trong tối ưu tài chính/luồng. |
| **Kruskal / Prim** $O(E\log V)$ | Kết nối tất cả đỉnh với tổng chi phí nhỏ nhất | Thiết kế mạng dây cáp, gom cụm phân cấp, giảm dư thừa vòng lặp mạng (Spanning Tree Protocol). |

![Các hàm Heuristic trên lưới và Bẫy đánh giá quá cao trong A*](images/da-real-heuristics.svg)

### 4.2. Bí quyết của A\*: $f(n) = g(n) + h(n)$
Nhìn hình `di-astar.svg` và `da-real-heuristics.svg`:
- **Dijkstra** lan tỏa tròn đều ra mọi phía như vết dầu loang vì chỉ nhìn chi phí đã đi $g(n)$ (mù hướng đích).
- **A\*** cộng thêm ước lượng khoảng cách còn lại tới đích $h(n)$ để ưu tiên mở các nút hướng thẳng về đích — có thể **giảm 80–95% số nút phải duyệt**!
- **Điều kiện sống còn của $h(n)$:**
  - **Chấp nhận được (Admissible, $h(n) \le h^*(n)$):** Không bao giờ ước lượng *lớn hơn* khoảng cách thật còn lại → đảm bảo tìm ra **đường ngắn nhất tuyệt đối**.
  - **Nhất quán (Consistent, $h(n) \le c(n,m) + h(m)$):** Thỏa bất đẳng thức tam giác → mỗi nút chỉ cần lấy ra khỏi heap **đúng 1 lần**, không bao giờ phải mở lại!
- **Chọn thước đo khớp cách robot di chuyển (Panel 1 hình trên):**
  - Robot chỉ đi ngang/dọc (4 hướng): dùng **Manhattan** $|\Delta x| + |\Delta y|$.
  - Robot đi được cả đường chéo (8 hướng): dùng **Octile** $\max(|\Delta x|, |\Delta y|) + (\sqrt{2}-1)\min(|\Delta x|, |\Delta y|)$. Nếu dùng Manhattan cho lưới 8 hướng ($7 > 5{,}24$), $h$ đã đánh giá quá cao → **mất đảm bảo tối ưu**!
  - Robot di chuyển tự do mọi góc: dùng **Euclid** $\sqrt{\Delta x^2 + \Delta y^2}$.
- **Bẫy thực chiến (Panel 2 hình trên):** Nếu tăng trọng số $h$ lên $3 h^*$ (Weighted A*), robot lao rất nhanh về phía đích và tránh duyệt nhiều nút, nhưng dễ bị "hố" đi vào đường vòng dài 14 m thay vì đường tối ưu 10 m.

### 4.3. Ba bất biến đồ thị cần nhớ khi thiết kế hệ thống mạng/robot
- **Tổng bậc $\sum \deg(v) = 2E$:** Mỗi cạnh có 2 đầu nên số đỉnh bậc lẻ luôn là số chẵn.
- **Cây có $V - 1$ cạnh:** Trong ROS 2, cây tọa độ **TF Tree** kết nối $V$ khung tọa độ (map, odom, base_link, lidar, camera...) phải có đúng $V-1$ phép biến đổi — nếu dư 1 cạnh sẽ tạo vòng lặp gây mâu thuẫn tọa độ!
- **Full mesh có $V(V-1)/2$ liên kết:** Một đội 10 robot kết nối ngang hàng toàn phần cần 45 kết nối; nhưng 100 robot cần **4.950 kết nối** (tăng bậc hai!) → phải chuyển sang kiến trúc phân cấp hoặc broker/mesh thưa.

---

## 5. Tổ hợp và số học mô-đun: Từ va chạm ID đến nền tảng bảo mật HTTPS/SSH

![Nghịch lý Ngày sinh trên băm 32-bit và RSA thu nhỏ](images/da-real-birthday-mod.svg)

### 5.1. Tổ hợp & Tổng cấp số — Đếm không gian tìm kiếm và băng thông
- **Hoán vị $n!$ / Tổ hợp $\binom{n}{k} = \frac{n!}{k!(n-k)!}$:** Dùng để tính số cách chọn cặp điểm tối thiểu trong **RANSAC** ([cheatsheet 04](../04-toi-uu-phuong-phap-so.md)) hoặc số tổ hợp siêu tham số khi chạy grid search.
- **Tổng cấp số cộng $\sum_{i=1}^n i = \frac{n(n+1)}{2}$:** Chính là số lần so sánh của vòng lặp lồng nhau `for i: for j > i` (tính ma trận khoảng cách giữa $n$ vật thể → $O(n^2)$).
- **Tổng cấp số nhân $\sum_{i=0}^n r^i = \frac{r^{n+1}-1}{r-1}$:** Xuất hiện trong kích thước cây nhị phân ($1 + 2 + 4 + \dots + 2^h = 2^{h+1}-1$) và hệ số chiết khấu phần thưởng trong Học tăng cường (Reinforcement Learning).

### 5.2. Nghịch lý Ngày sinh (Panel 1 hình trên) — Cái bẫy chết người của ID 32-bit
Trực giác con người hay nghĩ: *"Băm 32-bit có tới $2^{32} \approx 4{,}29$ tỉ giá trị, lưu vài trăm nghìn bản ghi thì làm sao trùng được?"*
- **Sự thật toán học:** Xác suất có **ít nhất một cặp trùng nhau** đạt 50% chỉ tại:
  $$k \approx 1{,}177\sqrt{N}$$
- Với băm 32-bit ($N = 2^{32}$), $\sqrt{N} = 2^{16} = 65\,536 \Rightarrow k \approx \mathbf{77\,163}$ phần tử!
- **Bài học thực chiến:** Tuyệt đối không dùng CRC32 hay hash 32-bit làm khóa chính / ID file cho hệ thống lớn. Hãy dùng **SHA-256** (50% va chạm ở $\sim 2^{128}$, lớn hơn cả số nguyên tử trên Trái Đất) hoặc **UUIDv4** (122 bit ngẫu nhiên).

### 5.3. Số học mô-đun, Euclid và RSA (Panel 2 hình trên)
- **Thuật toán Euclid $\gcd(a, b) = \gcd(b, a \bmod b)$:** Tìm ước chung lớn nhất trong $O(\log \min(a,b))$ bước; bản mở rộng (Extended Euclid) tìm ngay **nghịch đảo mô-đun $a^{-1} \bmod n$** (tồn tại khi và chỉ khi $\gcd(a, n) = 1$).
- **Định lý Fermat nhỏ ($a^{p-1} \equiv 1 \pmod p$):** Nền tảng của các phép kiểm tra số nguyên tố lớn (Miller–Rabin) và mật mã khóa công khai.
- **RSA thu nhỏ hoạt động ra sao?**
  1. Chọn hai số nguyên tố $p = 3, q = 11 \Rightarrow n = 33$, $\varphi(n) = (p-1)(q-1) = 20$.
  2. Chọn khóa công khai $e = 3$, tìm khóa bí mật $d = 7$ sao cho $3 \cdot 7 = 21 \equiv 1 \pmod{20}$.
  3. **Mã hóa bản rõ $m = 4$:** $c = 4^3 \bmod 33 = 64 \bmod 33 = \mathbf{31}$.
  4. **Giải mã bản mã $c = 31$:** $m = 31^7 \bmod 33 = \mathbf{4}$!
- **Quy tắc an toàn bắt buộc:** Thực tế phải dùng khóa **$\ge 2048$ bit** (hoặc thuật toán đường cong elliptic **Ed25519 / X25519** gọn nhẹ hơn nhiều cho IoT/MCU), luôn kèm **đệm OAEP** (nếu không cùng một bản rõ sẽ ra cùng bản mã, dễ bị đoán!), và **không bao giờ tự viết code mật mã** — hãy dùng OpenSSL, mbedTLS hoặc libsodium.

---

## 6. CRC (Cyclic Redundancy Check): Người gác cổng chống nhiễu đường truyền

Trên khung gầm robot, dây UART/CAN/Ethernet chạy sát bên động cơ công suất lớn phát ra nhiễu điện từ (EMI) liên tục lật bit dữ liệu. Một bit sai trong lệnh vận tốc bánh xe có thể biến `0,5 m/s` thành `5,0 m/s`!

![Phép chia XOR tính CRC-3 và kiểm tra khung truyền CAN/UART](images/da-real-crc-frame.svg)

### 6.1. Bản chất toán học: Phép chia đa thức trên trường nhị phân $\mathbb{F}_2$
Nhìn nửa trái hình trên với thông điệp `1101` và đa thức sinh bậc $r = 3$ là `1011` ($x^3 + x + 1$):
1. Nối thêm $r = 3$ số `0` vào cuối dữ liệu → `1101000`.
2. Chia từng bước cho `1011`, nhưng **không có nhớ/mượn** — mỗi bước trừ đơn giản là phép **XOR ($\oplus$)**!
3. Phần dư cuối cùng là **`001`** → gắn vào cuối thông điệp thành khung gửi **`1101001`**.
4. **Bên nhận:** Lấy toàn bộ khung `1101001` chia XOR lại cho `1011`. Vì đã cộng phần dư đúng bằng phần lệch, phép chia chắc chắn ra **dư `000`** nếu không có lỗi; hễ dư khác `000`, phần cứng báo lỗi gói tin ngay lập tức!

### 6.2. Sức mạnh và giới hạn của CRC trong thực tế
- **Bắt 100% mọi lỗi 1 bit** (chỉ cần đa thức sinh có từ 2 số hạng trở lên).
- **Bắt 100% mọi lỗi chùm (burst error) dài $\le r$ bit liên tiếp** (số hạng hằng bằng 1) — cực kỳ hợp với nhiễu tia lửa điện hay xung PWM động cơ vốn thường làm hỏng một đoạn bit liền nhau!
- **Bắt 100% mọi lỗi có số bit bị lật là số lẻ** (khi đa thức sinh chia hết cho $x + 1$).
- **Xác suất lỗi ngẫu nhiên lọt lưới:** $\approx 2^{-r}$ (với CRC-32 trên Ethernet/ZIP là $2^{-32} \approx 2{,}3 \times 10^{-10}$, tức chưa tới 1 phần 4 tỉ).
- **Cạm bẫy tích hợp firmware:** Hai bên giao tiếp dùng cùng tên "CRC-16" nhưng vẫn tính ra hai số khác nhau! Lý do: CRC có tới **5 tham số bắt buộc phải khớp**: (1) Đa thức sinh, (2) Giá trị khởi tạo `Init` (`0x0000` hay `0xFFFF`), (3) Đảo thứ tự bit đầu vào `RefIn`, (4) Đảo bit đầu ra `RefOut`, (5) Giá trị `XorOut` cuối cùng.
- **CRC KHÔNG phải bảo mật:** Bất kỳ ai sửa nội dung gói lệnh robot đều có thể tính lại CRC mới hợp lệ trong 1 micro-giây! Muốn chống giả mạo (ví dụ cập nhật OTA firmware cho robot), bắt buộc dùng **HMAC-SHA256** hoặc **chữ ký số Ed25519**.

---

## 7. Lập lịch thời gian thực (Real-Time Scheduling): Đảm bảo không bao giờ trễ hẹn

Trên PC thông thường, chương trình chậm 20 ms bạn chỉ thấy hơi khựng chuột. Trên bộ điều khiển bay drone hay robot tự hành, nếu tác vụ điều khiển dòng động cơ có chu kỳ $T = 4\text{ ms}$ bị trễ sang $5\text{ ms}$, vòng điều khiển mất pha và **robot rung lắc hoặc lật nhào ngay lập tức**!

![Biểu đồ Gantt lập lịch Rate Monotonic và phân tích thời gian đáp ứng R_i](images/da-real-rtos-sched.svg)

### 7.1. Độ tải CPU và hai thuật toán lập lịch kinh điển (1 lõi, tác vụ tuần hoàn, ngắt được)
Mỗi tác vụ $\tau_i$ có thời gian chạy xấu nhất $C_i$ (WCET) và chu kỳ lặp $T_i$. Tổng độ tải CPU là:
$$U = \sum_{i=1}^n \frac{C_i}{T_i}$$
1. **Rate Monotonic (RM — Ưu tiên cố định):** Chu kỳ $T_i$ càng ngắn (tần số càng cao), độ ưu tiên càng lớn. Cực kỳ dễ cài đặt trên FreeRTOS / Zephyr!
   - **Điều kiện đủ Liu–Layland:** $U \le n(2^{1/n} - 1)$ (với $n=1$: $100\%$; $n=2$: $82{,}8\%$; $n=3$: $78{,}0\%$; khi $n \to \infty$ tiến về $\ln 2 \approx \mathbf{69{,}3\%}$).
   - **Hiểu đúng ý nghĩa "điều kiện đủ":** Nếu $U \le 69{,}3\%$, bạn **chắc chắn 100%** không tác vụ nào trễ hạn. Nhưng nếu $U > 69{,}3\%$, chưa chắc đã thất bại — phải chạy kiểm tra chính xác thời gian đáp ứng!
2. **EDF (Earliest Deadline First — Ưu tiên động):** Tại mọi thời điểm, CPU chạy tác vụ có **hạn chót gần nhất**. Điều kiện **cần và đủ** (khi $D_i = T_i$) là **$U \le 1$** — khai thác tới **100% CPU**, nhưng phức tạp hơn khi quá tải (hiệu ứng domino làm nhiều tác vụ trễ hạn cùng lúc).

### 7.2. Kiểm tra chính xác thời gian đáp ứng $R_i$ (Nhìn biểu đồ Gantt hình trên)
Xét 3 tác vụ thực tế trên STM32:
- $\tau_1$ (Motor FOC): $C_1 = 1\text{ ms},\; T_1 = 4\text{ ms}$ (ưu tiên cao nhất).
- $\tau_2$ (Đọc IMU): $C_2 = 2\text{ ms},\; T_2 = 6\text{ ms}$ (ưu tiên nhì).
- $\tau_3$ (Gửi Telemetry): $C_3 = 3\text{ ms},\; T_3 = 12\text{ ms}$ (ưu tiên thấp nhất).

Tổng tải $U = \frac{1}{4} + \frac{2}{6} + \frac{3}{12} = 0{,}25 + 0{,}333 + 0{,}25 = \mathbf{0{,}833} > 0{,}780$ (vượt cận đủ RM!). Liệu $\tau_3$ có bị trễ hạn 12 ms không? Ta giải lặp phương trình đáp ứng:
$$R_i = C_i + B_i + \sum_{j \in hp(i)} \left\lceil \frac{R_i}{T_j} \right\rceil C_j$$
Với $B_3 = 0$, bắt đầu từ $R_3^{(0)} = C_3 = 3$:
- Lần 1: $R_3^{(1)} = 3 + \lceil 3/4 \rceil \cdot 1 + \lceil 3/6 \rceil \cdot 2 = 3 + 1 + 2 = 6\text{ ms}$.
- Lần 2: $R_3^{(2)} = 3 + \lceil 6/4 \rceil \cdot 1 + \lceil 6/6 \rceil \cdot 2 = 3 + 2 + 2 = 7\text{ ms}$.
- Lần 3: $R_3^{(3)} = 3 + \lceil 7/4 \rceil \cdot 1 + \lceil 7/6 \rceil \cdot 2 = 3 + 2 + 4 = 9\text{ ms}$.
- Lần 4: $R_3^{(4)} = 3 + \lceil 9/4 \rceil \cdot 1 + \lceil 9/6 \rceil \cdot 2 = 3 + 3 + 4 = 10\text{ ms}$.
- Lần 5: $R_3^{(5)} = 3 + \lceil 10/4 \rceil \cdot 1 + \lceil 10/6 \rceil \cdot 2 = 3 + 3 + 4 = \mathbf{10\text{ ms}}$ (hội tụ!).

Đối chiếu trên biểu đồ Gantt ở hình trên: $\tau_3$ bị $\tau_1$ và $\tau_2$ ngắt ngang nhiều lần nhưng vẫn hoàn thành đúng tại **$R_3 = 10\text{ ms} \le 12\text{ ms}$**, thậm chí còn dư 2 ms CPU rảnh! *(Lưu ý thêm: $B_i$ là thời gian bị chặn khi tác vụ ưu tiên thấp hơn đang giữ khóa Mutex — luôn bật **Priority Inheritance** trên RTOS để tránh nghịch đảo ưu tiên làm $B_i$ phình to!).*

---

## 8. Những cái bẫy thực chiến (Và hậu quả thật trên Firmware & Robot)

| Lỗi trong code | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| **Dịch bit số có dấu `1 << 31`** | Trong C/C++, `1` là `int` có dấu 32-bit; dịch sang bit dấu là **Undefined Behavior** — trình biên dịch tối ưu `-O2` có thể xóa bỏ hẳn cả nhánh kiểm tra thanh ghi! | Luôn viết hậu tố không dấu: **`1u << 31`** (hoặc `1ULL << n` cho 64-bit). |
| **So sánh tick bằng `now > deadline`** | Chạy thử trong phòng lab 2 tiếng hoàn hảo, đem ra nhà máy đúng **ngày thứ 49,7** bộ đếm `uint32_t` tràn về 0 → toàn bộ timer treo vĩnh viễn! | Luôn so sánh hiệu không dấu: **`(uint32_t)(now - start) >= timeout`**. |
| **Dùng A\* với $h$ quá lớn** | Robot đi nhanh hơn nhưng hay chọn đường vòng dài lê thê quanh kệ hàng mà kỹ sư vẫn tưởng đó là đường tối ưu. | Đảm bảo $h(n) \le h^*(n)$ (Octile cho 8 hướng, Euclid cho mọi hướng); nếu chủ đích dùng Weighted A* thì phải ghi rõ sai số tối đa $w$. |
| **Chỉ nhìn Big-O bỏ qua CPU Cache** | Dùng `std::map` ($O(\log n)$) hay linked list cho danh sách chỉ 15 vật thể → chậm hơn gấp 3–5× so với `std::vector` ($O(n)$) vì con trỏ nhảy lung tung gây cache miss! | Với $n$ nhỏ, ưu tiên **mảng phẳng liên tiếp** thân thiện cache; đo thực tế bằng profiler trước khi đổi cấu trúc. |
| **Trộn số có dấu và không dấu (`-1 < 1u`)** | Trong C, `-1` tự động ép sang `unsigned int` thành `4.294.967.295` → biểu thức `-1 < 1u` trả về **SAI (`false`)**! Có thể biến vòng lặp kiểm tra sai số thành vòng lặp vô tận. | Bật cờ biên dịch **`-Wall -Wsign-compare`** và ép kiểu rõ ràng cùng dấu trước khi so sánh. |

---

## Tóm lại một câu cho mỗi chương

1. **Logic & Đại số Boole:** Luật De Morgan giữ an toàn cho điều kiện dừng khẩn cấp, còn phép XOR phát hiện thay đổi bit và là nền tảng của CRC.
2. **Nhị phân, Bù hai & Bitwise:** Dùng `1u << n` để thao tác thanh ghi không làm hỏng bit lân cận, dùng hiệu không dấu `(uint32_t)(now - start)` để miễn nhiễm tràn đồng hồ 49,7 ngày, và Fixed-point khi MCU không có FPU.
3. **Độ phức tạp & Cấu trúc dữ liệu:** Dùng Ring Buffer $O(1)$ không `malloc` giữa ISR và Task, k-d Tree $O(\log n)$ cho LiDAR 3D, và nhớ rằng mảng phẳng luôn thắng ở $n$ nhỏ nhờ cache.
4. **Đồ thị & Tìm đường:** A\* dẫn đường nhanh hơn Dijkstra hàng chục lần nhờ heuristic $h(n)$, nhưng phải chọn đúng thước đo (Manhattan/Octile/Euclid) để giữ tính chấp nhận được $h \le h^*$.
5. **Tổ hợp & Số học mô-đun:** Băm 32-bit va chạm 50% chỉ sau ~77.000 mẫu (Nghịch lý Ngày sinh); bảo mật RSA dựa vào nghịch đảo mô-đun nhưng thực tế luôn dùng thư viện chuẩn kèm khóa $\ge 2048$-bit và OAEP.
6. **CRC:** Phép chia đa thức XOR bắt trọn lỗi 1 bit và lỗi chùm nhiễu EMI động cơ, nhưng không chống được kẻ tấn công cố ý (cần HMAC).
7. **Lập lịch thời gian thực:** Rate Monotonic đảm bảo an toàn dưới 69,3% CPU, nhưng phân tích thời gian đáp ứng $R_i$ có thể chứng minh hệ thống vẫn kịp hạn ở tải trên 80%; EDF đẩy được tới 100%.
8. **Lỗi hay gặp:** Dịch bit có dấu, trộn signed/unsigned và so sánh trực tiếp mốc tick là những bug ẩn mình kỹ nhất trên firmware nhúng.
