# 12. Lý thuyết thông tin, truyền thông và tính toán mạng

> **Dùng nhiều ở:** Network Infrastructure ([1.4](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/01-network-fundamentals/lessons/1.4-performance-fundamentals.md), [4.3](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/04-ip-addressing/lessons/4.3-subnetting-ip-planning.md), [5.5](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/05-routing-multicast-qos/lessons/5.5-qos-engineering.md), [6.1](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/06-wireless/lessons/6.1-rf-fundamentals.md)), Embedded (UART, CAN, RF), AI Engineering (entropy, cross-entropy).

## 1. Lý thuyết thông tin

| Đại lượng | Công thức |
|---|---|
| Lượng tin | $I(x) = -\log_2 p(x)$ bit |
| Entropy | $H(X) = -\sum_x p(x)\log_2 p(x)$, lớn nhất $\log_2 M$ khi phân bố đều |
| Cross-entropy | $H(p, q) = -\sum_x p(x)\log q(x) = H(p) + D_{KL}(p \Vert q)$ |
| Phân kỳ KL (Kullback–Leibler divergence) | $D_{KL}(p \Vert q) = \sum_x p(x)\log\dfrac{p(x)}{q(x)} \ge 0$, không đối xứng |
| Thông tin tương hỗ | $I(X;Y) = H(X) - H(X \mid Y)$ |
| Mã hóa nguồn | Độ dài trung bình của mã không mất mát $\ge H(X)$; Huffman đạt $< H(X) + 1$ |

![Entropy nhị phân và giới hạn Shannon](images/co-entropy.svg)

**Dung lượng kênh Shannon–Hartley** (nhiễu Gauss trắng, SNR (Signal-to-Noise Ratio) là tỉ số tuyến tính):

$$
C = B\log_2(1 + \mathrm{SNR})
$$

**Ví dụ số.** B = 20 MHz, SNR = 25 dB (316 lần): C ≈ 166 Mbit/s cho một luồng không gian. Không cách mã hóa nào vượt được.

## 2. Decibel

| Đại lượng | Công thức |
|---|---|
| Tỉ số công suất | $10\log_{10}(P_2/P_1)$ |
| Tỉ số biên độ (cùng trở kháng) | $20\log_{10}(V_2/V_1)$ |
| Công suất tuyệt đối | $P_{dBm} = 10\log_{10}(P_{mW})$ |

| dB | +1 | +3 | +6 | +10 | +20 | −3 | −10 |
|---|---|---|---|---|---|---|---|
| Công suất nhân | 1,26 | 2 | 4 | 10 | 100 | 0,5 | 0,1 |

| dBm | 30 | 20 | 10 | 0 | −30 | −67 | −90 |
|---|---|---|---|---|---|---|---|
| Công suất | 1 W | 100 mW | 10 mW | 1 mW | 1 µW | 0,2 nW | 1 pW |

Cộng dB với dBm được; **cộng dBm với dBm thì không**: 20 dBm + 20 dBm = 23 dBm.

## 3. Quỹ công suất vô tuyến

$$
P_{rx} = P_{tx} + G_{tx} + G_{rx} - L_{cáp} - \mathrm{FSPL} - L_{khác}
$$

$$
\mathrm{FSPL}_{dB} = 20\log_{10}(d_{km}) + 20\log_{10}(f_{MHz}) + 32{,}44
$$

![Quỹ công suất của một liên kết Wi-Fi 50 m](images/co-linkbudget.svg)

| Nội dung | Công thức |
|---|---|
| Bước sóng | $\lambda = c/f$: 2,4 GHz → 12,5 cm; 5,5 GHz → 5,5 cm |
| Nền nhiễu | $-174 + 10\log_{10}(B_{Hz}) + \mathrm{NF}$ dBm |
| SNR | $P_{rx} - \text{nền nhiễu}$ |
| Tăng đôi khoảng cách (tầm nhìn thẳng) | Mất thêm 6 dB |
| Tăng đôi bề rộng kênh | Nền nhiễu tăng 3 dB |
| Bán kính Fresnel thứ nhất tại điểm giữa | $8{,}66\sqrt{d_{km}/f_{GHz}}$ m; giữ thông thoáng ≥ 60% |

**Ví dụ số.** Kênh 20 MHz, NF (Noise Figure) = 7 dB: nền nhiễu ≈ −94 dBm. Thu được −67 dBm thì SNR ≈ 27 dB.

## 4. Độ trễ, thông lượng và hàng đợi

| Thành phần trễ | Công thức | Ví dụ |
|---|---|---|
| Nối tiếp hóa | Kích thước / tốc độ | 1500 byte ở 100 Mbit/s: 120 µs |
| Lan truyền | Khoảng cách / (≈ 2 · 10⁸ m/s trong cáp, sợi quang) | 1000 km: 5 ms một chiều |
| Hàng đợi | Phụ thuộc tải | Xem hình |

![Trễ tăng vọt khi tải gần 100%](images/co-queue.svg)

| Định luật | Công thức |
|---|---|
| Little | $L = \lambda W$: số phần tử = tốc độ đến × thời gian lưu |
| M/M/1 | $W = \dfrac{1}{\mu - \lambda}$, $L = \dfrac{\rho}{1-\rho}$ |
| M/D/1 | $W = \dfrac{1}{\mu}\left(1 + \dfrac{\rho}{2(1-\rho)}\right)$ |
| Tích băng thông–trễ | $\mathrm{BDP} = \text{tốc độ} \times \mathrm{RTT}$ |
| TCP (Transmission Control Protocol) giới hạn bởi cửa sổ | Thông lượng $\le \mathrm{cwnd}/\mathrm{RTT}$ |
| TCP Reno giới hạn bởi mất gói (Mathis) | $\approx \dfrac{\mathrm{MSS}}{\mathrm{RTT}}\sqrt{\dfrac{3}{2p}}$ |
| Amdahl | Tăng tốc $= \dfrac{1}{(1-f) + f/N}$ |

**Ví dụ số.** 100 Mbit/s với RTT (Round-Trip Time) 50 ms: BDP (Bandwidth–Delay Product) = 625 kB. Mất gói 0,01% với MSS (Maximum Segment Size) 1460 byte giới hạn Reno ở khoảng 28,6 Mbit/s.

**Hiệu suất Ethernet.** Khung TCP/IPv4 đầy MTU (Maximum Transmission Unit) 1500 chiếm 1538 byte trên dây (gồm preamble và khoảng cách khung), mang 1460 byte dữ liệu: tối đa 94,9%.

## 5. Địa chỉ IPv4 và IPv6

![Chia subnet bằng VLSM và phép AND với mask](images/co-subnet.svg)

| Prefix | Mask | Tổng địa chỉ | Host dùng được |
|---|---|---|---|
| /16 | 255.255.0.0 | 65536 | 65534 |
| /22 | 255.255.252.0 | 1024 | 1022 |
| /23 | 255.255.254.0 | 512 | 510 |
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |
| /29 | 255.255.255.248 | 8 | 6 |
| /30 | 255.255.255.252 | 4 | 2 |
| /31 | 255.255.255.254 | 2 | 2 (liên kết điểm–điểm, RFC (Request for Comments) 3021) |

- Mạng = IP (Internet Protocol) AND mask. Broadcast = mạng OR (NOT mask). Bước nhảy = 256 − octet của mask.
- VLSM (Variable-Length Subnet Mask): cấp từ subnet lớn nhất tới nhỏ nhất để không chồng lấn và không phân mảnh.
- Dải riêng (RFC 1918): 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16.
- IPv6: một LAN (Local Area Network) dùng /64; một /48 chứa 65536 mạng /64. Link-local là fe80::/10, ULA (Unique Local Address) là fc00::/7.

## 6. Mã hóa kênh và độ tin cậy

| Nội dung | Công thức |
|---|---|
| Khoảng cách Hamming $d$ | Phát hiện $d - 1$ lỗi, sửa $\lfloor(d-1)/2\rfloor$ lỗi |
| Hamming(7,4) | d = 3: sửa 1 bit |
| Xác suất gói lỗi theo BER (Bit Error Rate) (lỗi độc lập) | $1 - (1 - \mathrm{BER})^n$ |
| Sẵn sàng | $A = \dfrac{\mathrm{MTBF}}{\mathrm{MTBF} + \mathrm{MTTR}}$ |
| Nối tiếp / song song độc lập | $\prod A_i$ / $1 - \prod(1 - A_i)$ |

| Sẵn sàng | 99% | 99,9% | 99,99% | 99,999% |
|---|---|---|---|---|
| Ngừng mỗi năm | 3,65 ngày | 8,76 giờ | 52,6 phút | 5,26 phút |

**Ví dụ số.** BER 10⁻⁶, gói 12000 bit: xác suất gói lỗi ≈ 1,2%.

## 7. Lỗi hay gặp

- **Nhầm bit và byte.** 100 Mbit/s = 12,5 MB (megabyte)/s.
- **Dùng SNR theo dB trong công thức Shannon.** Đổi ra tỉ số tuyến tính trước.
- **Thiết kế tải trung bình 90%.** Trễ hàng đợi gấp 10 lần thời gian phục vụ và rất nhạy với đột biến.
- **Dùng RTT đo bằng ping để suy ra thông lượng.** Cần thêm cửa sổ TCP và tỉ lệ mất gói.
- **Cho rằng hai đường dự phòng là độc lập.** Cùng nguồn điện hoặc cùng tuyến cáp thì hỏng cùng lúc.

## Nguồn

1. C. E. Shannon, "A Mathematical Theory of Communication", *Bell System Technical Journal*, 1948: <https://doi.org/10.1002/j.1538-7305.1948.tb01338.x>. Mục 1.
2. D. J. C. MacKay, *Information Theory, Inference, and Learning Algorithms*, Cambridge University Press, 2003: <https://www.inference.org.uk/itila/>. Mục 1, 6.
3. ITU-R, *Recommendation P.525: Calculation of free-space attenuation*: <https://www.itu.int/rec/R-REC-P.525/en>. Mục 3.
4. L. Peterson, B. Davie, *Computer Networks: A Systems Approach*: <https://book.systemsapproach.org/>. Mục 4.
5. L. Kleinrock, *Queueing Systems, Volume 1: Theory*, Wiley, 1975. Hàng đợi.
6. M. Mathis và cộng sự, "The Macroscopic Behavior of the TCP Congestion Avoidance Algorithm", *ACM SIGCOMM CCR*, 1997: <https://doi.org/10.1145/263932.264023>.
7. IETF: [RFC 4632](https://www.rfc-editor.org/rfc/rfc4632) (CIDR), [RFC 1918](https://www.rfc-editor.org/rfc/rfc1918) (địa chỉ riêng), [RFC 3021](https://www.rfc-editor.org/rfc/rfc3021) (/31), [RFC 4291](https://www.rfc-editor.org/rfc/rfc4291) (IPv6).
