# 15. Giao thức mạng: Chuyển mạch, định tuyến, truyền tải — Hiểu sâu qua thế giới thực (Mạng nhà kho Robot tự hành & ROS 2)

> **Tài liệu đồng hành cùng:** [15-giao-thuc-mang.md](../15-giao-thuc-mang.md) (bản tóm tắt bảng thông số, AD, DSCP và cổng để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một nhà kho thông minh vận hành 30 robot tự hành (AMR) chạy ROS 2**. Các robot kết nối Wi-Fi công nghiệp về hệ thống Switch tầng 2 (chia VLAN cho Điều khiển Robot và Camera giám sát), đi qua các Router OSPF/ECMP và đường hầm WireGuard/VXLAN tới máy chủ điều phối trung tâm, đồng thời giao tiếp với PLC băng chuyền qua Modbus/TCP và đồng bộ thời gian LiDAR–Camera dưới 1 µs bằng PTP. Mọi con số byte, MTU, VLAN, OSPF cost hay cửa sổ tắc nghẽn TCP dưới đây đều quyết định xem đội robot có chạy mượt hay đứng chôn chân giữa kho.

---

## 1. Đóng gói và phần đầu: Hành trình của một gói dữ liệu từ ROS 2 ra sợi cáp

![Các phần đầu của một gói TCP/IPv4 trên Ethernet](../images/np-encap.svg)

Khi robot gửi một gói ảnh camera hoặc trạng thái vị trí lên server, dữ liệu được "bọc" qua từng lớp phong bì — mỗi lớp chiếm thêm một số byte cố định:
- **Trên dây vật lý (Wireshark không hiện):** **Preamble + SFD (8 byte)** để đồng bộ xung nhịp đầu thu và **khoảng nghỉ IFG (12 byte)** giữa hai khung liên tiếp. Tổng 20 byte này vẫn chiếm thời gian trên đường truyền 1 Gbit/s!
- **Tầng 2 (Ethernet):** Header **14 byte** + mã kiểm tra lỗi **FCS 4 byte** = 18 byte. Khung Ethernet tối thiểu là **64 byte** (payload 46–1500 byte).
- **Thẻ VLAN 802.1Q (+4 byte):** Chèn ngay vào header Ethernet, chứa **VID 12 bit** (dùng được 1–4094 để tách mạng) và **PCP 3 bit** (đánh dấu độ ưu tiên QoS ở tầng 2).
- **Tầng 3 (IPv4 / IPv6):** IPv4 tốn **20–60 byte**; IPv6 cố định **40 byte**, bỏ checksum tầng 3 (tăng tốc router) và **router không tự phân mảnh** gói IPv6.
- **Tầng 4 (TCP / UDP):** TCP tốn **20–60 byte**; UDP gọn nhẹ chỉ **8 byte**.
  - **MSS (Maximum Segment Size):** Phần dữ liệu tối đa trong 1 phân đoạn TCP để gói vừa khít **MTU = 1500 byte** của Ethernet:
    $$\mathrm{MSS}_{\text{IPv4}} = 1500 - 20 - 20 = 1460\text{ byte}, \qquad \mathrm{MSS}_{\text{IPv6}} = 1500 - 40 - 20 = 1440\text{ byte}$$

### 1.1. Đường hầm (VXLAN, GRE, WireGuard) và Hố đen PMTUD

![Đường hầm VPN VXLAN, Vượt MTU 1500 byte và Hố đen PMTUD](images/np-real-mtu-tunnel.svg)

Hãy xem sự cố kinh điển khi triển khai VPN quản trị đội robot từ xa (hình trên):
- **Vấn đề:** Một đường hầm bọc thêm một lớp phong bì mới bên ngoài gói gốc: **GRE (+24 byte)**, **VXLAN (+50 byte)**, **WireGuard qua IPv4 (+60 byte)**. Nếu gói gốc của robot đã đầy 1500 byte, sau khi bọc WireGuard nó phình lên **1560 byte** → vượt quá MTU 1500 byte của đường Internet!
- **Hố đen PMTUD (Path MTU Discovery Blackhole):**
  - Hệ điều hành hiện đại (Linux trên robot) luôn bật cờ **DF = 1 (Don't Fragment)** trên IPv4 (và IPv6 mặc định không phân mảnh). Khi router đường hầm nhận gói 1560 byte, nó **loại bỏ gói** và gửi ngược lại bản tin **ICMP "Packet Too Big"** báo cho robot hạ kích thước gói xuống 1440 byte.
  - Nếu một quản trị viên "cẩn thận quá mức" cấu hình firewall **chặn toàn bộ ICMP**, thông báo đó biến mất!
  - **Triệu chứng cực kỳ khó chịu:** Lệnh `ping` hoặc bắt tay TCP `SYN/SYN-ACK` (chỉ 40–60 byte) lọt qua ngon lành → bạn mở SSH hay kết nối dashboard robot được ngay, nhưng vừa tải khung ảnh camera hoặc lệnh `ls -la` dài là **kết nối treo cứng im lìm**!
- **Hai cách xử lý chuẩn:** (1) Luôn cho phép các bản tin ICMP cần thiết (Type 3 Code 4 trên IPv4, Type 2 trên IPv6) đi qua firewall; và (2) **Kẹp MSS (TCP MSS Clamping)** ở router biên đường hầm (hạ MSS xuống 1400 byte ngay trong gói SYN) kết hợp hạ MTU giao diện đường hầm tương ứng.

---

## 2. Chuyển mạch tầng 2: Switch vận chuyển khung trong nhà kho như thế nào?

![Chuyển mạch Tầng 2 Nhà kho Robot: VLAN Trunk, RSTP và LACP](images/np-real-l2-vlan-stp.svg)

### 2.1. Học MAC, ARP và VLAN Access / Trunk
- **Học MAC tự động:** Switch không biết trước robot nào cắm cổng nào. Khi Robot A gửi khung đầu tiên qua Cổng 1, switch ghi vào bảng MAC: `MAC_A → Cổng 1` (hết hạn mặc định sau **300 giây** không thấy lưu lượng). Nếu MAC đích chưa có trong bảng, switch **flood** (đẩy ra mọi cổng khác trong cùng VLAN).
- **ARP (Address Resolution Protocol):** Robot biết IP của máy chủ là `10.20.1.10` nhưng cần địa chỉ MAC để đóng khung Ethernet. Nó hét lên toàn VLAN bằng gói **broadcast** *"Ai có IP 10.20.1.10?"*, máy chủ trả lời riêng bằng **unicast** MAC của mình. Bảng ARP lưu tạm vài phút.
- **Cổng Access vs Cổng Trunk (nửa trái hình trên):**
  - **Access:** Nối trực tiếp tới thiết bị đầu cuối (Access Point Wi-Fi robot thuộc VLAN 10, Camera kho thuộc VLAN 20). Khung đi ra cổng Access **không gắn thẻ 802.1Q** vì camera/PLC không hiểu thẻ VLAN.
  - **Trunk:** Đường trục nối giữa các Switch với nhau, chở **nhiều VLAN trên cùng 1 sợi cáp** bằng cách gắn thẻ 802.1Q (4 byte) để đầu kia biết khung nào của VLAN 10, khung nào của VLAN 20 (trừ **native VLAN** không gắn thẻ).

### 2.2. STP / RSTP: Ngăn chặn bão Broadcast trong 1 giây
- Nhà kho luôn kéo thêm cáp dự phòng giữa Switch Khu A và Switch Khu B (nửa trái hình trên) để nếu đứt cáp chính thì robot không mất kết nối. Nhưng ở tầng 2 **không có trường TTL** như tầng 3: nếu có vòng lặp vật lý, chỉ 1 gói ARP broadcast sẽ chạy vòng tròn nhân bản vô hạn và **đánh sập toàn bộ mạng trong vài giây** (*Broadcast Storm*)!
- **STP / RSTP** bầu ra một **Root Bridge** (switch có **Bridge ID nhỏ nhất** — ưu tiên mặc định `32768`, chỉnh theo bước `4096`; ta luôn đặt Core Switch ở mức `4096` để làm gốc) rồi tính đường ngắn nhất theo chi phí chuẩn **802.1D-2004**:
  - `100 Mbit/s` → chi phí **200 000**; `1 Gbit/s` → **20 000**; `10 Gbit/s` → **2 000**.
- Cổng dư thừa bị đưa vào trạng thái **BLOCK**. Khi cáp chính bị xe nâng cán đứt, STP cổ điển mất tới **30–50 giây** mới mở đường phụ (robot đã dừng khẩn cấp hết!), còn **RSTP** hội tụ chỉ dưới **1–2 giây**.

### 2.3. LACP (802.3ad) và Multicast IPv4 → MAC
- **LACP (nửa phải hình trên):** Gộp 2 cáp 1 Gbit/s thành 1 đường logic 2 Gbit/s để tăng băng thông và dự phòng. Nhưng hãy nhớ: switch **băm theo luồng** (IP/Port nguồn–đích) để các gói của cùng 1 luồng đi chung 1 sợi cáp, tránh đảo thứ tự gói TCP. Do đó **một luồng TCP tải file duy nhất không bao giờ vượt quá 1 Gbit/s** — bạn chỉ tận dụng được 2 Gbit/s khi có nhiều robot/luồng chạy đồng thời!
- **Ánh xạ Multicast IPv4 → MAC:** Gắn tiền tố `01:00:5e` + **23 bit thấp** của địa chỉ IP multicast (trong khi IP multicast có 28 bit nhóm → mất 5 bit giữa). Hệ quả: có tới **$2^5 = 32$ nhóm IP multicast khác nhau dùng chung 1 địa chỉ MAC** (điều cần biết khi gỡ lỗi ROS 2 DDS multicast lọc ở tầng 2!).

---

## 3. Định tuyến: Chọn đường đi liên mạng nhanh, chính xác và dự phòng

![Định tuyến L3: Longest Prefix Match, OSPF Cost và ECMP](images/np-real-routing-ecmp.svg)

### 3.1. Luật sắt khi Router tra bảng định tuyến
Khi router nhận gói tin gửi tới Robot `10.20.1.55`, nó xét theo đúng **3 tầng thứ tự bất di bất dịch** (nửa trái hình trên):
1. **Khớp tiền tố dài nhất (Longest Prefix Match) LUÔN thắng trước!** Tuyến `10.20.1.0/24` (học qua OSPF, AD = 110) vẫn thắng tuyệt đối tuyến `10.20.0.0/16` (tuyến tĩnh Static, AD = 1) vì 24 bit cụ thể hơn 16 bit!
2. **Khoảng cách quản trị (AD — Administrative Distance):** Chỉ đem ra so sánh khi hai giao thức khác nhau cùng quảng bá **chính xác một tiền tố** (ví dụ cùng là `10.20.1.0/24`). Số nhỏ hơn đáng tin hơn: `Connected (0) < Static (1) < eBGP (20) < OSPF (110) < IS-IS (115) < RIP (120) < iBGP (200)`.
3. **Metric:** Chỉ so sánh giữa các đường đi trong **cùng một giao thức** (ví dụ so OSPF Cost với nhau).

### 3.2. Ba họ giao thức định tuyến & Cái bẫy OSPF Cost + BFD
- **Vector khoảng cách (RIP):** Chỉ đếm số hop (tối đa 15 hop), không quan tâm đường 10 Mbps hay 10 Gbps, hội tụ chậm và dễ dính lỗi "đếm tới vô cùng" → hầu như chỉ còn trong sách giáo khoa.
- **Trạng thái liên kết (OSPF, IS-IS):** Mọi router trong cùng vùng (*area*) đều nắm bản đồ toàn mạng giống hệt nhau và tự chạy thuật toán **Dijkstra** tìm đường ngắn nhất. Chia nhiều *area* giúp giới hạn phạm vi lan truyền bản tin **LSA**.
  - **Cái bẫy OSPF Cost mặc định:** Công thức $\text{Cost} = \frac{\text{Băng thông tham chiếu}}{\text{Băng thông giao diện}}$. Vì băng thông tham chiếu mặc định từ thập niên 1990 là **100 Mbit/s**, mọi cổng từ 100 M, 1 G đến 10 G đều bị làm tròn thành **Cost = 1** — router tưởng cáp 100 Mbps nhanh ngang cáp quang 10 Gbps!
  - **Cách sửa chuẩn:** Nâng băng thông tham chiếu lên **100 Gbit/s** trên **tất cả** router OSPF (lúc đó `1G = 100`, `10G = 10`, `100G = 1`).
  - **Hội tụ nhanh với BFD:** Bộ đếm Hello/Dead mặc định của OSPF là **10 s / 40 s** — chờ 40 giây mới phát hiện đứt cáp thì cả đội robot đã treo sạch! Kết hợp **BFD (Bidirectional Forwarding Detection)** bắn gói kiểm tra mỗi 50 ms × 3 lần mất = **150 ms** là chuyển hướng xong!
- **Vector đường đi (BGP — TCP cổng 179):** Xương sống của Internet và trung tâm dữ liệu lớn. Thay vì chọn đường ngắn nhất về vật lý, BGP chọn theo **chính sách** theo chuỗi ưu tiên rút gọn: *Weight cao (Cisco) → Local Preference cao → Tự khởi tạo → AS Path ngắn → Origin (IGP < EGP < incomplete) → MED thấp → eBGP hơn iBGP → Metric IGP tới next-hop thấp → Router ID thấp*.

### 3.3. ECMP (Equal-Cost Multi-Path)
Khi có 2 đường đi ngang chi phí (nửa phải hình trên), router chia tải bằng cách **băm 5-tuple** `(IP nguồn, IP đích, Giao thức, Port nguồn, Port đích)`. Giống LACP, mọi gói của Robot 1 đi trọn trên Đường 1, Robot 2 đi trọn trên Đường 2 → **không bị đảo thứ tự gói**. Tuy nhiên, nếu có một luồng "voi" (*elephant flow*, ví dụ 1 server đang đồng bộ bản đồ 3D hàng chục GB) thì luồng đó vẫn chỉ dồn lên 1 nhánh duy nhất gây lệch tải.

---

## 4. TCP, UDP và QUIC: Đường ống tin cậy vs Đường ống thời gian thực

![Bắt tay ba bước, truyền dữ liệu và đóng kết nối TCP](../images/np-tcp.svg)

### 4.1. Bên trong cơ chế tin cậy của TCP
- **Chi phí thiết lập (RTT):** Bắt tay 3 bước TCP (`SYN → SYN-ACK → ACK`) tốn **1 RTT** trước khi gửi được byte dữ liệu đầu tiên; thêm mã hóa **TLS 1.3** tốn thêm **1 RTT** nữa (tổng 2 RTT).
- **Cửa sổ nhận (Receive Window) & Window Scale:** Trường 16 bit gốc chỉ báo được tối đa 64 KiB — quá nhỏ cho mạng Gigabit! Nhờ tùy chọn **Window Scale** (nhân tới $2^{14}$), cửa sổ nhận mở rộng lên tới **~1 GiB**, đủ lấp đầy đường truyền BDP lớn.
- **Phát hiện mất gói (RTO vs Fast Retransmit):**
  - Nếu mất gói lẻ giữa dòng, bên nhận gửi **3 ACK trùng** (*3 duplicate ACKs*) → bên gửi **phát lại nhanh** ngay lập tức mà không cần chờ hết giờ.
  - Nếu mất sạch cả loạt gói, bên gửi chờ hết bộ đếm **RTO** (RFC 6298): $\mathrm{RTO} = \mathrm{SRTT} + 4\,\mathrm{RTTVAR}$ (với $\alpha = 1/8, \beta = 1/4$; tối thiểu 1 s theo RFC, **Linux hạ xuống 200 ms** để phản ứng nhanh hơn).
- **Trạng thái `TIME_WAIT` (2 MSL — Linux giữ 60 giây):** Luôn nằm ở **phía chủ động đóng kết nối trước**, nhằm đảm bảo mọi gói tin đi lạc từ phiên cũ đã chết hẳn trên mạng trước khi tái sử dụng cặp cổng đó.
- **Thông lượng trần của TCP:** $\text{Throughput}_{\max} = \frac{\min(\mathrm{cwnd}, \mathrm{rwnd})}{\mathrm{RTT}}$.

### 4.2. Cửa sổ tắc nghẽn: Slow Start, Reno, CUBIC và BBR

![Cửa sổ tắc nghẽn của TCP Reno theo thời gian](../images/np-cwnd.svg)

- **Ví dụ số cực quan trọng về Slow Start:** Cửa sổ khởi tạo hiện đại là **IW = 10 MSS** (RFC 6928, tức $10 \times 1460 = 14{,}6\text{ kB}$). Để lấp đầy đường truyền có $\mathrm{BDP} = 625\text{ kB}$ (100 Mbit/s, RTT 50 ms), số RTT cần thiết là:
  $$\log_2\left(\frac{\mathrm{BDP}}{\mathrm{IW}}\right) = \log_2\left(\frac{625\,000}{14\,600}\right) \approx 5{,}4 \rightarrow 6\text{ RTT} = 300\text{ ms}$$
  - **Ý nghĩa thực tế:** Nếu robot chỉ tải một tệp cấu hình **100 kB**, quá trình tải đã kết thúc trước khi TCP kịp tăng tốc lên băng thông đỉnh! Với các API và tệp nhỏ, **giảm RTT quan trọng hơn nhiều so với nâng băng thông từ 100 Mbps lên 1 Gbps**.

![Chặn đầu hàng HoL của TCP vs QUIC và So sánh Reno CUBIC BBR](images/np-real-tcp-quic-hol.svg)

Nhìn nửa phải hình trên để thấy sự tiến hóa của 3 thuật toán điều khiển tắc nghẽn:
- **Reno (AIMD):** Tăng chậm `+1 MSS/RTT`, hễ mất 1 gói là cắt thẳng một nửa (`×0,5`). Trên mạng tốc độ cao, mỗi lần mất gói lẻ trên Wi-Fi làm Reno tụt thê thảm và mất rất lâu mới leo lại đỉnh.
- **CUBIC (mặc định trên Linux):** Chỉ giảm `×0,7` khi mất gói, sau đó leo theo hàm bậc ba $W(t) = C(t - K)^3 + W_{\max}$ ($C = 0{,}4$) — lao vút lên gần đỉnh cũ $W_{\max}$ rồi mới dò chậm lại, cực kỳ hợp với đường truyền BDP lớn.
- **BBR (Google):** Thay vì đợi đến khi tràn hàng đợi mất gói mới giảm tốc (gây *bufferbloat*), BBR chủ động đo **băng thông nút cổ chai (BtlBw)** và **RTT nhỏ nhất (RTprop)** để giữ lượng dữ liệu trên dây đúng bằng BDP — vừa đạt tốc độ tối đa vừa giữ độ trễ cực thấp!

### 4.3. UDP và QUIC: Giải phóng khỏi "Chặn đầu hàng" (Head-of-Line Blocking)
- **UDP:** Gửi đi không bắt tay, không đảm bảo thứ tự, không điều khiển tắc nghẽn. Với robot điều khiển thời gian thực (ROS 2 DDS, RTP video), nhận dữ liệu vị trí **mới nhất** quan trọng hơn nhiều việc đứng chờ phát lại một gói cũ từ 200 ms trước!
- **QUIC (nền tảng của HTTP/3 — nửa trái hình trên):** Chạy trên UDP, tích hợp sẵn mã hóa TLS 1.3 nên thiết lập kết nối chỉ mất **1 RTT** (và **0-RTT** khi nối lại!). Đặc biệt, QUIC mở nhiều **stream độc lập** trong cùng 1 kết nối: khi Wi-Fi nhà kho làm rơi 1 gói thuộc Stream A, chỉ riêng Stream A dừng chờ phát lại, còn Stream B và C vẫn giao dữ liệu tới ứng dụng ngay lập tức — xóa sổ hoàn toàn lỗi **chặn đầu hàng (HoL blocking)** của TCP!

---

## 5. QoS (Quality of Service): Làn ưu tiên cho lệnh dừng khẩn cấp khi mạng nghẽn

![QoS trong Mạng Robot: Hàng đợi ưu tiên DSCP và Token Bucket](images/np-real-qos-bucket.svg)

Một nguyên tắc kỹ sư mạng phải khắc cốt ghi tâm: **QoS KHÔNG tạo thêm một bit băng thông nào cả — nó chỉ phát huy tác dụng khi đường truyền bị nghẽn**, giúp gói quan trọng được chen lên đầu hàng thay vì bị chết chìm sau hàng gigabyte file log!

### 5.1. Đánh dấu DSCP (RFC 4594) và Ngân sách thời gian thực
Trường DSCP (6 bit trong header IP) phân loại lưu lượng thành các lớp chuẩn:
- **EF (Expedited Forwarding — DSCP 46, nhị phân `101110`):** Làn xe cứu thương! Dùng cho **thoại** và **lệnh điều khiển/dừng khẩn cấp (E-Stop)** của robot. Theo chuẩn **ITU-T G.114** cho thoại tương tác: trễ một chiều **$\le 150\text{ ms}$**, jitter **$< 30\text{ ms}$**, mất gói **$< 1\%$**.
- **CS6 (DSCP 48):** Dành cho các giao thức điều khiển sống còn của bản thân mạng (OSPF, BGP, BFD) để router không bị mất kết nối khi mạng quá tải.
- **AF41 (DSCP 34):** Video tương tác (camera điều khiển robot từ xa).
- **AF11–AF13 (DSCP 10, 12, 14):** Dữ liệu nền ưu tiên thấp (công thức tổng quát $\mathrm{AF}_{xy} = 8x + 2y$, trong đó $x$ là lớp hàng đợi, $y$ là xác suất bị loại bỏ khi nghẽn).
- **CS0 / BE (DSCP 0):** Best Effort mặc định (tải ROS bag, sao lưu bản đồ).

### 5.2. Trễ nối tiếp hóa & Token Bucket (Policer vs Shaper)
- **Trễ nối tiếp hóa (Serialization Delay):** Trên một đường truyền chậm **1 Mbit/s** (như liên kết vô tuyến tầm xa), chỉ riêng việc đẩy một gói lớn **1500 byte** ($12\,000\text{ bit}$) lên dây đã mất trọn **$12\text{ ms}$**! Nếu gói E-Stop đến ngay sau khi gói 1500 byte bắt đầu phát, nó buộc phải chờ 12 ms — đó là lý do trên đường chậm cần phân mảnh và xen kẽ (*Link Fragmentation and Interleaving*).
- **Token Bucket (tốc độ nạp $r$, dung tích burst $b$):** Tổng lượng byte được phép đi qua trong khoảng thời gian $t$ luôn bị chặn bởi $\le b + rt$ (nửa phải hình trên). Khi lưu lượng vượt quá số token hiện có:
  - **Policer:** Cắt thẳng tay — **loại bỏ (drop)** hoặc đánh dấu lại DSCP thấp hơn ngay lập tức. Ưu điểm: không thêm trễ; nhược điểm: làm TCP mất gói phải phát lại.
  - **Shaper:** Xếp các gói vượt vào **hàng đợi (buffer)** chờ có token mới thả ra đều đặn. Ưu điểm: ít mất gói hơn; nhược điểm: tăng độ trễ (delay) và jitter.
- **Lưu ý triển khai:** QoS phải được cấu hình **đồng nhất từ đầu đến cuối đường đi**; chỉ gắn nhãn DSCP ở robot mà Switch/Router không cấu hình hàng đợi tương ứng (hoặc cổng biên xóa sạch DSCP về 0) thì hoàn toàn vô nghĩa!

---

## 6. Dịch vụ và cổng hay gặp trong hạ tầng Robot & Doanh nghiệp

![Bản đồ Cổng và Dịch vụ Mạng trong Hệ thống Robot ROS 2 và Nhà máy](images/np-real-services-ros2.svg)

| Dịch vụ | Cổng | Bản chất & Ứng dụng trong thế giới thực |
|---|---|---|
| **DHCP** | UDP **67 / 68** | Cấp IP tự động theo 4 bước **DORA** (*Discover → Offer → Request → Ack*). Vì gói Discover là broadcast tầng 2 nên khi DHCP server nằm ở VLAN/subnet khác, router bắt buộc bật **DHCP Relay** (`ip helper-address`). |
| **DNS** | UDP/TCP **53** | Dịch tên miền sang IP. Dùng UDP cho truy vấn thường, chuyển sang **TCP** khi bản tin trả lời lớn (DNSSEC) hoặc đồng bộ vùng (*zone transfer*). Giá trị **TTL** quyết định thời gian bản ghi được lưu cache. |
| **NTP** | UDP **123** | Đồng bộ đồng hồ hệ thống với sai số cỡ **mili-giây** trong mạng LAN và hàng chục ms qua WAN — đủ cho log server và chứng chỉ TLS. |
| **PTP (IEEE 1588)** | UDP **319 / 320** | Đồng bộ thời gian siêu chính xác **dưới 1 µs** nhờ đóng dấu thời gian trực tiếp ở phần cứng card mạng (NIC). Bắt buộc dùng để khớp dấu thời gian giữa **LiDAR 3D và Camera** trên robot tự hành! |
| **SSH / HTTPS** | TCP **22**, **443** | Quản trị robot an toàn qua SSH; giao tiếp Web/REST API qua HTTPS. Riêng **HTTP/3** (QUIC) chạy trên **UDP 443**. |
| **SNMP** | UDP **161 / 162** | Giám sát nhiệt độ, tải cổng switch/router (161 để hỏi định kỳ, **162** cho cảnh báo chủ động *trap*). |
| **BGP** | TCP **179** | Trao đổi định tuyến giữa các hệ thống tự trị (AS) và trong kiến trúc Leaf-Spine của Data Center. |
| **Modbus/TCP, MQTT, OPC UA** | TCP **502**, **1883** (8883 TLS), **4840** | Bộ ba công nghiệp & IoT: đọc/ghi thanh ghi PLC băng chuyền (Modbus/TCP), đẩy telemetry đội robot lên Cloud (MQTT/TLS), và chuẩn hóa dữ liệu nhà máy thông minh (OPC UA). |
| **DDS RTPS (ROS 2)** | UDP **7400** + offset theo `ROS_DOMAIN_ID` | Nền tảng giao tiếp của **ROS 2** (`/scan`, `/odom`, `/cmd_vel`). Dùng **UDP Multicast** để các nút tự phát hiện nhau không cần Master trung tâm như ROS 1. |

---

## 7. Lỗi hay gặp trong thực chiến (Và cách bắt bệnh ngay lập tức)

| Lỗi thường gặp | Triệu chứng thực tế trong nhà kho / hệ thống | Cách xử lý đúng |
|---|---|---|
| **Chặn toàn bộ ICMP trên firewall** | SSH/HTTP mở kết nối được bình thường nhưng treo cứng ngay khi gửi file hoặc luồng dữ liệu lớn qua VPN/VXLAN (hố đen PMTUD). | Cho phép ICMP `Fragmentation Needed` / `Packet Too Big` và kẹp TCP MSS ở biên đường hầm. |
| **Sai MTU giữa hai đầu liên kết** | OSPF bị kẹt vĩnh viễn ở trạng thái **`ExStart` / `Exchange`**; gói Jumbo Frame 9000 byte (camera công nghiệp GigE Vision) bị loại âm thầm. | Kiểm tra khớp MTU ở cả 2 đầu cổng (`ping -M do -s 1472` trên Linux) và bật đồng bộ Jumbo Frame suốt dọc đường đi. |
| **Định tuyến bất đối xứng qua firewall có trạng thái** | Gói đi qua Firewall A (tạo phiên), gói về đi vòng qua đường khác không qua A (hoặc qua Firewall B chưa biết phiên đó) → bị drop đột ngột. | Đảm bảo định tuyến đối xứng ở biên firewall hoặc đồng bộ bảng trạng thái (HA Cluster). |
| **Mong 1 luồng TCP nhanh gấp đôi nhờ LACP / ECMP** | Gộp 2 cáp 1G nhưng copy 1 file ROS bag lớn từ robot về server vẫn đứng ở mức tối đa ~115 MB/s (1 Gbit/s). | Hiểu đúng bản chất băm theo luồng: muốn vượt 1 Gbit/s cho 1 luồng đơn phải nâng cấp tốc độ cổng vật lý (2.5G / 10G) hoặc dùng tải song song nhiều kết nối. |
| **Tắt STP để "đỡ phức tạp"** | Chỉ cần kỹ thuật viên cắm nhầm 1 sợi dây mạng nối 2 cổng switch trên cùng bàn làm việc là **bão broadcast đánh sập toàn bộ nhà kho trong 3 giây**. | Luôn bật **RSTP**, gắn **BPDU Guard** ở cổng Access và định rõ Root Bridge trên Core Switch. |
| **Đánh dấu DSCP nhưng không cấu hình hàng đợi** | Đã gắn `DSCP 46` cho gói điều khiển robot nhưng khi backup log, độ trễ vẫn vọt lên hàng trăm ms. | Cấu hình chính sách hàng đợi ưu tiên (LLQ/Strict Priority) đồng nhất trên mọi Switch/Router dọc tuyến và kiểm tra thiết bị biên không xóa dấu DSCP. |
| **Quên hạ TTL DNS trước khi chuyển đổi server** | Đổi IP máy chủ điều phối robot nhưng nhiều robot và client vẫn cứ gọi về IP cũ suốt nhiều giờ sau đó. | Hạ DNS TTL xuống thấp (ví dụ 60–300 giây) **trước ngày chuyển đổi vài ngày**, chuyển xong mới nâng lại. |

---

## Tóm lại một câu cho mỗi chương

1. **Đóng gói & Phần đầu:** Mỗi tầng mạng thêm một lớp header cố định; đi qua đường hầm (VXLAN/GRE/WireGuard) phải hạ MTU hoặc kẹp MSS và không được chặn ICMP gây hố đen PMTUD.
2. **Chuyển mạch tầng 2:** Switch học MAC tự động, tách miền broadcast bằng VLAN 802.1Q, chặn bão vòng lặp bằng RSTP và chia tải LACP theo từng luồng.
3. **Định tuyến:** Router luôn chọn tiền tố dài nhất trước AD và Metric; trên OSPF phải nâng băng thông tham chiếu lên 100 Gbit/s và gắn BFD để hội tụ dưới 150 ms.
4. **TCP, UDP & QUIC:** Với tệp nhỏ thì RTT quyết định tốc độ; CUBIC/BBR vượt trội Reno trên đường BDP lớn, còn QUIC chạy trên UDP giúp xóa sổ lỗi chặn đầu hàng của TCP.
5. **QoS:** Không tạo thêm băng thông mà chỉ phân xử công bằng khi nghẽn bằng hàng đợi DSCP (EF cho thời gian thực) và Token Bucket (Policer cắt thẳng vs Shaper xếp hàng).
6. **Dịch vụ & Cổng:** Nắm vững DHCP/DNS cho vận hành, PTP (< 1 µs) cho đồng bộ LiDAR–Camera, bộ ba công nghiệp Modbus/MQTT/OPC UA và UDP 7400+ multicast của ROS 2 DDS.
7. **Lỗi hay gặp:** Tránh chặn sạch ICMP, lệch MTU, định tuyến bất đối xứng qua firewall, tắt STP và quên hạ DNS TTL trước khi nâng cấp hạ tầng.
