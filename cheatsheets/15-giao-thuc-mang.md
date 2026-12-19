# 15. Giao thức mạng: chuyển mạch, định tuyến, truyền tải

> **Dùng nhiều ở:** Network Infrastructure ([2.2](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/02-osi-tcpip/lessons/2.2-tcp-ip-model-va-qua-trinh-dong-goi.md), [2.5](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/02-osi-tcpip/lessons/2.5-transport-layer-tcp-udp-quic.md), [3.2](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/03-switching-vlan/lessons/3.2-vlan-trunking.md), [3.3](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/03-switching-vlan/lessons/3.3-loop-prevention-va-link-aggregation.md), [5.2](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/05-routing-multicast-qos/lessons/5.2-dynamic-routing-igp.md), [5.3](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/05-routing-multicast-qos/lessons/5.3-bgp-ecmp-tunneling.md), [5.5](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/05-routing-multicast-qos/lessons/5.5-qos-engineering.md), [7.1](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/07-services-linux/lessons/7.1-core-network-services.md)), Embedded (Ethernet, MQTT), SLAM & Nav2 (DDS, robot qua Wi-Fi), AI Engineering ([0.2](https://github.com/namlp198/ai-engineering-master-curriculum/blob/main/00-engineering-prerequisites/lessons/0.2-giao-thuc-web-va-api.md)).
>
> **Đọc trước:** [12. Trễ, BDP, subnet](12-thong-tin-truyen-thong-mang.md), [11. Số nhị phân](11-toan-roi-rac-thuat-toan.md). Phần tính subnet, BDP và công thức Mathis nằm ở cheatsheet 12, không lặp lại ở đây.

## 1. Đóng gói và phần đầu

![Các phần đầu của một gói TCP/IPv4 trên Ethernet](images/np-encap.svg)

| Phần | Byte | Ghi chú |
|---|---|---|
| Preamble + SFD (Start Frame Delimiter), khoảng nghỉ IFG (Inter-Frame Gap) | 8 + 12 | Chiếm thời gian trên dây, không thấy trong Wireshark |
| Ethernet header + FCS (Frame Check Sequence) | 14 + 4 | Khung tối thiểu 64 byte, payload 46–1500 |
| Thẻ 802.1Q | 4 | VID (VLAN Identifier) 12 bit (1–4094 dùng được), PCP (Priority Code Point) 3 bit |
| IPv4 / IPv6 | 20–60 / 40 | IPv6 không có checksum, router không phân mảnh |
| TCP (Transmission Control Protocol) / UDP (User Datagram Protocol) | 20–60 / 8 | MSS (Maximum Segment Size) = MTU (Maximum Transmission Unit) − 40 với IPv4 (1460), − 60 với IPv6 (1440) |
| VXLAN (Virtual eXtensible Local Area Network) / GRE (Generic Routing Encapsulation) / WireGuard (ngoài IPv4) | 50 / 24 / 60 | Hạ MTU bên trong đường hầm tương ứng |

**MTU.** Gói lớn hơn MTU trên đường đi: IPv4 có DF (Don't Fragment) = 1 và IPv6 đều bị loại, router gửi lại ICMP (Internet Control Message Protocol) "packet too big". Chặn ICMP là gây hố đen PMTUD (Path MTU Discovery): kết nối mở được nhưng treo khi truyền dữ liệu lớn. Cách xử lý: cho phép ICMP cần thiết, hoặc kẹp MSS ở biên đường hầm.

## 2. Chuyển mạch tầng 2

| Cơ chế | Ghi nhớ |
|---|---|
| Học MAC (Media Access Control) | Ghi MAC nguồn → cổng; MAC đích chưa biết thì flood; mục hết hạn sau 300 s mặc định |
| ARP (Address Resolution Protocol) | Hỏi broadcast "ai có IP (Internet Protocol) X", trả lời unicast; bảng ARP thường hết hạn sau vài phút |
| Access / trunk | Access thuộc một VLAN (Virtual Local Area Network), không gắn thẻ; trunk mang nhiều VLAN có thẻ, trừ native VLAN |
| STP (Spanning Tree Protocol) / RSTP (Rapid Spanning Tree Protocol) | Root là bridge ID (Identifier) nhỏ nhất (ưu tiên mặc định 32768, bước 4096); STP hội tụ 30–50 s, RSTP thường dưới 1–2 s |
| Chi phí đường STP (802.1D-2004) | 100 Mbit/s: 200000; 1 Gbit/s: 20000; 10 Gbit/s: 2000 |
| LACP (Link Aggregation Control Protocol) (802.3ad) | Băm theo luồng: một luồng TCP không bao giờ nhanh hơn một liên kết thành viên |
| Multicast IPv4 → MAC | 01:00:5e + 23 bit thấp của địa chỉ nhóm: 32 nhóm IP chung một MAC |

## 3. Định tuyến

- **Khớp tiền tố dài nhất** quyết định trước; khoảng cách quản trị AD (Administrative Distance) chỉ dùng để chọn giữa các nguồn cùng một tiền tố; metric so sánh trong cùng một giao thức.

| Nguồn tuyến (Cisco) | Connected | Static | eBGP (external Border Gateway Protocol) | OSPF (Open Shortest Path First) | IS-IS (Intermediate System to Intermediate System) | RIP (Routing Information Protocol) | iBGP (internal Border Gateway Protocol) |
|---|---|---|---|---|---|---|---|
| AD | 0 | 1 | 20 | 110 | 115 | 120 | 200 |

| Loại | Giao thức | Đặc điểm |
|---|---|---|
| Vector khoảng cách | RIP | Đếm hop, tối đa 15; hội tụ chậm, đếm tới vô cùng |
| Trạng thái liên kết | OSPF, IS-IS | Mỗi router có bản đồ đầy đủ, chạy Dijkstra; chia vùng (area) để giới hạn LSA (Link-State Advertisement) |
| Vector đường đi | BGP (Border Gateway Protocol) | Chọn theo chính sách và AS (Autonomous System) path; TCP 179 |

**OSPF.** Chi phí = băng thông tham chiếu / băng thông giao diện. Tham chiếu mặc định 100 Mbit/s nên mọi liên kết từ 100 Mbit/s trở lên đều có chi phí 1: nâng lên 100 Gbit/s thì 1G = 100, 10G = 10, 100G = 1, và phải đặt giống nhau trên mọi router. Hello/dead mặc định 10/40 s; hội tụ nhanh dùng BFD (Bidirectional Forwarding Detection) (ví dụ 50 ms × 3 = 150 ms).

**Thứ tự chọn đường BGP (rút gọn):** weight cao (Cisco) → local preference cao → tự khởi tạo → AS path ngắn → origin IGP (Interior Gateway Protocol) < EGP (Exterior Gateway Protocol) < incomplete → MED (Multi-Exit Discriminator) thấp → eBGP hơn iBGP → metric IGP tới next hop thấp → router ID thấp.

**ECMP (Equal-Cost Multi-Path).** Chia tải theo hàm băm 5-tuple; các gói của một luồng đi cùng đường nên không bị đảo thứ tự. Một vài luồng lớn ("elephant") vẫn có thể làm lệch tải.

## 4. TCP, UDP và QUIC

![Bắt tay ba bước, truyền dữ liệu và đóng kết nối TCP](images/np-tcp.svg)

| Nội dung | Giá trị |
|---|---|
| Thiết lập | 1 RTT (Round-Trip Time) trước byte dữ liệu đầu tiên; TLS (Transport Layer Security) 1.3 thêm 1 RTT; QUIC gộp cả hai thành 1 RTT, 0-RTT khi nối lại |
| Cửa sổ nhận | Trường 16 bit × window scale (tới $2^{14}$) → tối đa khoảng 1 GiB (gibibyte) |
| RTO (Retransmission Timeout, RFC (Request for Comments) 6298) | $\mathrm{SRTT} + 4\,\mathrm{RTTVAR}$, với $\alpha = 1/8$, $\beta = 1/4$; tối thiểu 1 s theo RFC, Linux dùng 200 ms |
| Phát lại nhanh | Sau 3 ACK (Acknowledge) trùng, không chờ RTO |
| Cửa sổ tắc nghẽn ban đầu | 10 MSS (RFC 6928) |
| TIME_WAIT | 2 MSL (Maximum Segment Lifetime); Linux giữ 60 s ở phía đóng trước |
| Thông lượng tối đa | $\min(\mathrm{cwnd}, \mathrm{rwnd}) / \mathrm{RTT}$ |

![Cửa sổ tắc nghẽn của TCP Reno theo thời gian](images/np-cwnd.svg)

*Mô phỏng: slow start nhân đôi cwnd mỗi RTT tới ssthresh, sau đó tăng 1 MSS mỗi RTT. Mất gói (3 ACK trùng) giảm cwnd một nửa.*

| Thuật toán | Phản ứng |
|---|---|
| Reno | Tăng cộng, giảm nhân AIMD (Additive Increase, Multiplicative Decrease): +1 MSS/RTT, ×0,5 khi mất gói |
| CUBIC (mặc định Linux) | $W(t) = C(t - K)^3 + W_{max}$, $C = 0{,}4$, giảm ×0,7: hồi phục nhanh trên đường BDP (Bandwidth–Delay Product) lớn |
| BBR (Bottleneck Bandwidth and Round-trip propagation time) | Ước lượng băng thông nút cổ chai và RTT nhỏ nhất, không coi mất gói là tín hiệu chính |

**Ví dụ số.** Slow start cần $\log_2(\mathrm{BDP}/\mathrm{IW})$ RTT để lấp đường truyền. BDP 625 kB, IW (Initial Window) = 10 × 1460 byte: khoảng 5,4 → 6 RTT, tức 300 ms ở RTT 50 ms. Tải một tệp 100 kB sẽ xong trước khi tới tốc độ đỉnh: với tệp nhỏ, RTT quan trọng hơn băng thông.

**UDP** không có điều khiển tắc nghẽn, không đảm bảo thứ tự: ứng dụng (RTP (Real-time Transport Protocol), DDS (Data Distribution Service), QUIC) tự lo. **QUIC** chạy trên UDP, mã hóa sẵn, nhiều stream độc lập nên mất một gói không chặn các stream khác (khác TCP bị chặn đầu hàng).

## 5. QoS

| Lớp (RFC 4594) | DSCP (Differentiated Services Code Point) | Giá trị | Dùng cho |
|---|---|---|---|
| EF (Expedited Forwarding) | 101110 | 46 | Thoại, điều khiển thời gian thực |
| AF41 | 100010 | 34 | Video tương tác |
| CS6 | 110000 | 48 | Giao thức điều khiển mạng |
| AF11–AF13 | | 10, 12, 14 | Dữ liệu ưu tiên thấp; AFxy = 8x + 2y |
| CS0 BE (Best Effort) | 000000 | 0 | Mặc định |

| Nội dung | Công thức |
|---|---|
| Token bucket (rate $r$, burst $b$) | Byte cho qua trong khoảng $t$: $\le b + r t$ |
| Policer / shaper | Policer loại hoặc đánh dấu lại gói vượt; shaper xếp hàng chờ (thêm trễ) |
| Trễ nối tiếp hóa | 1500 byte trên 1 Mbit/s mất 12 ms: lý do cần phân mảnh và xen kẽ cho thoại trên đường chậm |
| Ngân sách thoại (ITU-T (International Telecommunication Union – Telecommunication Standardization Sector) G.114) | Trễ một chiều ≤ 150 ms, jitter < 30 ms, mất gói < 1% |

QoS (Quality of Service) chỉ có tác dụng khi có nghẽn và phải được cấu hình đồng nhất trên toàn đường đi; nó không tạo thêm băng thông.

## 6. Dịch vụ và cổng hay gặp

| Dịch vụ | Cổng | Ghi nhớ |
|---|---|---|
| DHCP (Dynamic Host Configuration Protocol) | UDP 67/68 | DORA (Discover, Offer, Request, Acknowledge): Discover, Offer, Request, Ack; khác subnet cần relay |
| DNS (Domain Name System) | UDP/TCP 53 | TTL (Time To Live) quyết định thời gian lan truyền thay đổi; TCP khi trả lời lớn, zone transfer |
| NTP (Network Time Protocol) | UDP 123 | Sai số cỡ ms trong LAN (Local Area Network), hàng chục ms qua WAN (Wide Area Network) |
| PTP (Precision Time Protocol, IEEE (Institute of Electrical and Electronics Engineers) 1588) | UDP 319/320 | Dưới µs khi có đóng dấu thời gian phần cứng |
| SSH (Secure Shell), HTTPS (Hypertext Transfer Protocol Secure) | TCP 22, 443 | HTTP/3 (Hypertext Transfer Protocol version 3) dùng UDP 443 |
| SNMP (Simple Network Management Protocol) | UDP 161/162 | 162 cho trap |
| BGP | TCP 179 | |
| Modbus/TCP, MQTT (Message Queuing Telemetry Transport), OPC UA (Open Platform Communications Unified Architecture) | TCP 502, 1883 (8883 TLS), 4840 | Giao thức công nghiệp, IoT (Internet of Things) |
| DDS RTPS (Real-Time Publish-Subscribe) | UDP 7400 + offset theo domain | ROS (Robot Operating System) 2; dùng multicast để tìm nút |

## 7. Lỗi hay gặp

- **Chặn toàn bộ ICMP.** Làm hỏng PMTUD; kết nối treo khi truyền gói lớn qua đường hầm.
- **Sai MTU giữa hai đầu.** OSPF kẹt ở trạng thái ExStart; gói jumbo bị loại âm thầm.
- **Định tuyến bất đối xứng qua firewall có trạng thái.** Chiều về không khớp phiên nên bị chặn.
- **Mong một luồng TCP nhanh hơn nhờ gộp liên kết.** LACP và ECMP chia theo luồng, không theo gói.
- **Tắt STP để "đỡ phức tạp".** Một vòng lặp tầng 2 tạo bão broadcast làm sập cả mạng trong vài giây.
- **Đánh dấu DSCP mà không cấu hình hàng đợi.** Không có tác dụng; hoặc thiết bị biên ghi đè dấu.
- **Đặt TTL DNS dài trước khi chuyển hệ thống.** Thay đổi mất hàng giờ mới tới mọi client; hạ TTL trước vài ngày.

## Nguồn

1. L. Peterson, B. Davie, *Computer Networks: A Systems Approach*: <https://book.systemsapproach.org/>. Chuyển mạch, định tuyến, điều khiển tắc nghẽn.
2. IEEE, *802.1Q-2022: Bridges and Bridged Networks* (VLAN, RSTP, chi phí đường) và *802.1AX-2020: Link Aggregation*.
3. IETF, truyền tải: [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293) (TCP), [RFC 5681](https://www.rfc-editor.org/rfc/rfc5681) (điều khiển tắc nghẽn), [RFC 6298](https://www.rfc-editor.org/rfc/rfc6298) (RTO), [RFC 6928](https://www.rfc-editor.org/rfc/rfc6928) (IW 10), [RFC 7323](https://www.rfc-editor.org/rfc/rfc7323) (window scale), [RFC 9438](https://www.rfc-editor.org/rfc/rfc9438) (CUBIC), [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000) (QUIC).
4. IETF, IP và định tuyến: [RFC 791](https://www.rfc-editor.org/rfc/rfc791), [RFC 8200](https://www.rfc-editor.org/rfc/rfc8200) (IPv6), [RFC 1191](https://www.rfc-editor.org/rfc/rfc1191) và [RFC 8201](https://www.rfc-editor.org/rfc/rfc8201) (PMTUD), [RFC 2328](https://www.rfc-editor.org/rfc/rfc2328) (OSPFv2), [RFC 4271](https://www.rfc-editor.org/rfc/rfc4271) (BGP-4), [RFC 7348](https://www.rfc-editor.org/rfc/rfc7348) (VXLAN).
5. IETF, QoS: [RFC 2474](https://www.rfc-editor.org/rfc/rfc2474) (DSCP), [RFC 4594](https://www.rfc-editor.org/rfc/rfc4594) (lớp dịch vụ), [RFC 3246](https://www.rfc-editor.org/rfc/rfc3246) (EF).
6. ITU-T, *Recommendation G.114: One-way transmission time*, 2003: <https://www.itu.int/rec/T-REC-G.114>.
7. N. Cardwell và cộng sự, "BBR: Congestion-Based Congestion Control", *ACM Queue*, 2016: <https://queue.acm.org/detail.cfm?id=3022184>.
8. Cisco, *What Is Administrative Distance?*: <https://www.cisco.com/c/en/us/support/docs/ip/border-gateway-protocol-bgp/15986-admin-distance.html>. Bảng AD.
