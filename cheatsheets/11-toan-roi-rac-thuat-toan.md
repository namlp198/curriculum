# 11. Toán rời rạc và thuật toán

> **Dùng nhiều ở:** Embedded Systems ([Module 01](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/01-Engineering-Fundamentals/01-Mathematics-for-Embedded.md), [15](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/04-Firmware-Engineering/15-Data-Structures-and-Algorithms.md), [16](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/04-Firmware-Engineering/16-Real-Time-Systems.md)), Network ([4.1](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/04-ip-addressing/lessons/4.1-number-systems-bitwise-logic.md), OSPF), SLAM & Nav2 ([3.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/03-nav2/lessons/3.3-lap-ke-hoach-toan-cuc.md)), AI Engineering.

## 1. Logic và đại số Boole

| Luật | Dạng AND | Dạng OR |
|---|---|---|
| De Morgan | $\neg(A \cdot B) = \neg A + \neg B$ | $\neg(A + B) = \neg A \cdot \neg B$ |
| Phân phối | $A(B + C) = AB + AC$ | $A + BC = (A+B)(A+C)$ |
| Hấp thụ | $A(A + B) = A$ | $A + AB = A$ |
| XOR (eXclusive OR) | $A \oplus A = 0$ | $A \oplus B \oplus B = A$ |

Kéo theo: $p \Rightarrow q$ tương đương $\neg q \Rightarrow \neg p$ (phản đảo), nhưng **không** tương đương $q \Rightarrow p$.

## 2. Số nhị phân và bù hai

![Vòng tròn số bù hai 4 bit](images/di-twos.svg)

| Thao tác bit (C, kiểu không dấu) | Biểu thức |
|---|---|
| Đặt bit n | `x \|= (1u << n)` |
| Xóa bit n | `x &= ~(1u << n)` |
| Đảo bit n | `x ^= (1u << n)` |
| Đọc trường rộng w từ bit n (w < 32) | `(x >> n) & ((1u << w) - 1u)` |
| Kiểm tra lũy thừa của 2 | `x && !(x & (x - 1))` |
| Làm tròn lên bội của 2ᵏ | `(x + (1u << k) - 1) & ~((1u << k) - 1)` |
| Hiệu hai mốc tick, đúng cả khi tràn | `(uint32_t)(now - start)` |

| Hex | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bin | 0000 | 0001 | 0010 | 0011 | 0100 | 0101 | 0110 | 0111 | 1000 | 1001 | 1010 | 1011 | 1100 | 1101 | 1110 | 1111 |

**Fixed-point Qm.n:** giá trị thật = số nguyên · 2⁻ⁿ. Tích của Qa.b và Qc.d có b + d bit phần lẻ.

## 3. Độ phức tạp

![Tốc độ tăng của các lớp độ phức tạp](images/di-growth.svg)

| Cấu trúc | Tìm | Chèn | Xóa | Ghi chú |
|---|---|---|---|---|
| Mảng | $O(n)$ | $O(n)$ | $O(n)$ | Truy cập theo chỉ số $O(1)$, thân thiện cache |
| Mảng đã sắp xếp | $O(\log n)$ | $O(n)$ | $O(n)$ | Tìm nhị phân |
| Ring buffer | | $O(1)$ | $O(1)$ | Hàng đợi ISR (Interrupt Service Routine) và task, không cấp phát động |
| Bảng băm | $O(1)$ trung bình | $O(1)$ trung bình | $O(1)$ trung bình | Xấu nhất $O(n)$ |
| Cây cân bằng | $O(\log n)$ | $O(\log n)$ | $O(\log n)$ | Duyệt theo thứ tự |
| Heap nhị phân | Nhỏ nhất: $O(1)$ | $O(\log n)$ | Nhỏ nhất: $O(\log n)$ | Hàng đợi ưu tiên |
| k-d tree | Gần nhất: $O(\log n)$ trung bình | | | Ít chiều (điểm 3D) |

**Định lý Master** cho $T(n) = aT(n/b) + \Theta(n^d)$:

| Điều kiện | $T(n)$ | Ví dụ |
|---|---|---|
| $d > \log_b a$ | $\Theta(n^d)$ | $2T(n/2) + n^2$ |
| $d = \log_b a$ | $\Theta(n^d\log n)$ | Merge sort, FFT (Fast Fourier Transform) |
| $d < \log_b a$ | $\Theta(n^{\log_b a})$ | Nhân Karatsuba: $n^{1{,}585}$ |

## 4. Đồ thị và tìm đường

![Dijkstra và A* trên cùng bản đồ](images/di-astar.svg)

| Thuật toán | Điều kiện | Độ phức tạp | Ứng dụng |
|---|---|---|---|
| BFS (Breadth-First Search) | Cạnh cùng trọng số | $O(V + E)$ | Số bước ít nhất |
| DFS (Depth-First Search) | | $O(V + E)$ | Sắp xếp topo, phát hiện chu trình |
| Dijkstra | Trọng số không âm | $O((V + E)\log V)$ | OSPF (Open Shortest Path First), NavFn |
| A* | $h$ không đánh giá quá cao | Phụ thuộc $h$ | Lập đường cho robot |
| Bellman–Ford | Không có chu trình âm | $O(VE)$ | Định tuyến distance-vector |
| Kruskal, Prim | Đồ thị vô hướng | $O(E\log V)$ | Cây khung nhỏ nhất |

- A* mở nút có $f(n) = g(n) + h(n)$ nhỏ nhất. $h$ **chấp nhận được** khi $h(n) \le h^\ast(n)$: cho đường tối ưu nếu được phép mở lại nút. $h$ **nhất quán** khi $h(n) \le c(n, m) + h(m)$: mỗi nút chỉ cần mở một lần.
- Lưới 4 hướng: dùng Manhattan. Lưới 8 hướng: octile $\max(\Delta) + (\sqrt{2}-1)\min(\Delta)$. Mọi hướng: Euclid.
- Đồ thị vô hướng: $\sum\deg(v) = 2E$. Cây có $V - 1$ cạnh. Full mesh có $V(V-1)/2$ liên kết.

## 5. Tổ hợp và số học mô-đun

| Nội dung | Công thức |
|---|---|
| Hoán vị / tổ hợp | $n!$ / $\binom{n}{k} = \dfrac{n!}{k!(n-k)!}$ |
| Tổng cấp số | $\sum_{i=1}^{n} i = \frac{n(n+1)}{2}$; $\sum_{i=0}^{n} r^i = \frac{r^{n+1}-1}{r-1}$ |
| Nghịch đảo mô-đun | $a^{-1} \bmod n$ tồn tại khi $\gcd(a, n) = 1$ |
| Fermat nhỏ | $a^{p-1} \equiv 1 \pmod p$ khi $p$ nguyên tố, $p \nmid a$ |
| Euclid | $\gcd(a, b) = \gcd(b, a \bmod b)$ |
| Ngày sinh: 50% có va chạm | Khoảng $1{,}177\sqrt{N}$ phần tử |

**Ví dụ số.** Băm 32 bit đạt 50% khả năng va chạm ở khoảng 77.000 phần tử, không phải 2 tỉ.

**RSA (Rivest–Shamir–Adleman) thu nhỏ.** p = 3, q = 11 → n = 33, φ = 20; e = 3, d = 7 vì 3·7 ≡ 1 (mod 20). Mã hóa 4: 4³ mod 33 = 31. Giải mã: 31⁷ mod 33 = 4. Thực tế dùng khóa từ 2048 bit và đệm OAEP (Optimal Asymmetric Encryption Padding); không tự viết mật mã.

## 6. CRC

Coi thông điệp là đa thức hệ số 0/1, thêm $r$ số 0, chia XOR cho đa thức sinh bậc $r$; phần dư là CRC (Cyclic Redundancy Check).

**Ví dụ số.** Thông điệp 1101, đa thức sinh 1011 (x³ + x + 1): 1101000 chia 1011 dư **001**, khung gửi đi là 1101001. Bên nhận chia lại được dư 000.

| Khả năng phát hiện | Điều kiện |
|---|---|
| Mọi lỗi 1 bit | Đa thức sinh có từ 2 số hạng |
| Mọi lỗi chùm dài ≤ r bit | Số hạng hằng bằng 1 |
| Mọi lỗi số bit lẻ | Đa thức sinh chia hết cho x + 1 |
| Lỗi ngẫu nhiên lọt lưới | Xác suất khoảng $2^{-r}$ |

Hai bên phải thống nhất: đa thức, giá trị khởi tạo, đảo bit vào/ra, XOR cuối. CRC không chống được người cố ý sửa; muốn vậy dùng HMAC (Hash-based Message Authentication Code) hoặc chữ ký.

## 7. Lập lịch thời gian thực

| Nội dung | Công thức |
|---|---|
| Độ tải CPU (Central Processing Unit) | $U = \sum_i C_i/T_i$ |
| Rate Monotonic, điều kiện đủ | $U \le n(2^{1/n} - 1)$: 1; 0,828; 0,780; … → 0,693 |
| EDF (Earliest Deadline First), điều kiện cần và đủ ($D_i = T_i$) | $U \le 1$ |
| Thời gian đáp ứng (kiểm tra chính xác) | $R_i = C_i + B_i + \sum_{j \in hp(i)}\lceil R_i/T_j\rceil C_j$, lặp tới khi hội tụ |

Áp dụng cho tác vụ tuần hoàn, ngắt được, một lõi. $B_i$ là thời gian bị chặn bởi tác vụ ưu tiên thấp hơn. $hp(i)$ là tập tác vụ ưu tiên cao hơn.

**Ví dụ số.** (C; T) = (1; 4), (2; 6), (3; 12): U = 0,833 vượt 0,780 nên điều kiện đủ không kết luận được. Tính chính xác: R₃ = 10 ≤ 12, vẫn lập lịch được.

## 8. Lỗi hay gặp

- **Dịch bit số có dấu**, ví dụ `1 << 31`. Dùng `1u << 31`.
- **So sánh tick bằng `now > deadline`.** Sai khi bộ đếm tràn; so sánh hiệu.
- **Dùng A\* với $h$ quá lớn** mà vẫn cho rằng đường là tối ưu.
- **Chỉ nhìn Big-O.** Với n nhỏ, mảng tuyến tính thường nhanh hơn cây hoặc bảng băm vì cache.
- **Trộn có dấu và không dấu** trong phép so sánh C: `-1 < 1u` là sai.

## Nguồn

1. E. Lehman, F. T. Leighton, A. R. Meyer, *Mathematics for Computer Science*, MIT 6.042J: <https://ocw.mit.edu/courses/6-042j-mathematics-for-computer-science-spring-2015/>. Mục 1, 5.
2. T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein, *Introduction to Algorithms*, 4th ed., MIT Press, 2022: <https://mitpress.mit.edu/9780262046305/introduction-to-algorithms/>. Mục 3, 4.
3. S. M. LaValle, *Planning Algorithms*, Cambridge University Press, 2006: <https://lavalle.pl/planning/>. Dijkstra, A*.
4. P. Koopman, *Best CRC Polynomials*, Carnegie Mellon University: <https://users.ece.cmu.edu/~koopman/crc/>. Mục 6.
5. C. L. Liu, J. W. Layland, "Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment", *Journal of the ACM*, 1973: <https://doi.org/10.1145/321738.321743>. Mục 7.
6. IETF, *RFC 8017: PKCS #1 RSA Cryptography Specifications*: <https://www.rfc-editor.org/rfc/rfc8017>.
