# 18. CAN bus chuyên sâu: Classical CAN, CAN FD và các giao thức tầng trên

> **Dùng nhiều ở:** Embedded Systems ([Module 13](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/13-Serial-and-Fieldbus.md), [20](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/05-Advanced-Embedded/20-Communication-Protocol-Design.md), [Project 03](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/07-Project-Laboratory/Project-03-Communication-Gateway.md), [Project 09](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/07-Project-Laboratory/Project-09-Robot-DCU.md)), Network ([11.2](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/11-industrial-iot/lessons/11.2-giao-thuc-cong-nghiep-iot.md), [13.1](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/13-robotics-networking/lessons/13.1-kien-truc-hai-mien-mang-tren-robot-onboard-vs-offb.md)), SLAM & Nav2 ([3.7](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/03-nav2/lessons/3.7-bo-chuyen-lenh-chuyen-dong-motion-command-adapter.md), [6.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/06-system-integration/lessons/6.3-tich-hop-cam-bien.md)).
>
> **Đọc trước:** [14. Ngoại vi và RTOS](14-vi-dieu-khien-rtos.md), [11. CRC và lập lịch](11-toan-roi-rac-thuat-toan.md), [05. Mạch điện](05-mach-dien-tin-hieu-tuong-tu.md).
>
> **Quy ước:** bit **0 = dominant**, **1 = recessive**. "Khung" là frame. Thời gian tính cho ID (Identifier) chuẩn 11 bit nếu không ghi khác. Ví dụ STM32 dùng FDCAN (Flexible Data-rate CAN) của STM32G4 và bxCAN (basic extended CAN) của STM32F4 như giáo trình Embedded.

## 1. Mô hình và kiến trúc

| Tiêu chí | UART (Universal Asynchronous Receiver-Transmitter) | SPI (Serial Peripheral Interface) | I²C (Inter-Integrated Circuit) | CAN (Controller Area Network) |
|---|---|---|---|---|
| Cấu trúc | Điểm–điểm | Một master, mỗi slave một CS | Một (hoặc vài) master, địa chỉ 7 bit | Đa master, không có địa chỉ nút |
| Tín hiệu | Đơn cực | Đơn cực | Cực máng hở | Vi sai, chịu nhiễu đồng pha |
| Phát hiện lỗi | Parity (tùy chọn) | Không | ACK/NACK (Acknowledge / Negative Acknowledge) | CRC (Cyclic Redundancy Check), 5 loại lỗi, tự phát lại, tự cô lập nút hỏng |
| Khoảng cách | Vài m | Trên mạch in | Trên mạch in | 40 m ở 1 Mbit/s tới khoảng 500 m ở 100 kbit/s |

**Một nút CAN** gồm ba phần: MCU (Microcontroller Unit) chạy ứng dụng; **bộ điều khiển CAN** (thường nằm trong MCU) lo đóng khung, phân xử, CRC, bộ đếm lỗi, bộ lọc; **transceiver** đổi TX/RX (Transmit / Receive) logic sang cặp vi sai CAN_H/CAN_L.

**ID là nội dung, không phải địa chỉ.** Mọi khung được phát quảng bá. ID cho biết khung chứa gì ("tốc độ bánh trái") và quyết định mức ưu tiên. Mỗi nút dùng **bộ lọc chấp nhận** trong phần cứng để chỉ nhận các ID mình cần.

| Phiên bản | Chuẩn | Dữ liệu | Tốc độ | Ghi chú |
|---|---|---|---|---|
| CAN 2.0A / 2.0B (Classical CAN) | ISO (International Organization for Standardization) 11898-1 | 0–8 byte | Tới 1 Mbit/s | ID 11 bit / 29 bit |
| CAN FD (CAN with Flexible Data-rate) | ISO 11898-1:2015 | Tới 64 byte | Pha dữ liệu thường 2–5 Mbit/s, tới 8 | Phân xử vẫn ở tốc độ thường |
| CAN XL | ISO 11898-1:2024 | Tới 2048 byte | Tới 20 Mbit/s với transceiver SIC (Signal Improvement Capability) XL | Cho tải lớn, có thể chở khung Ethernet |

## 2. Lớp vật lý

![Mức điện áp CAN_H, CAN_L và hiệu điện áp](images/can-levels.svg)

| Trạng thái | CAN_H | CAN_L | $V_{diff}$ | Bộ thu hiểu là |
|---|---|---|---|---|
| Recessive (1) | ≈ 2,5 V | ≈ 2,5 V | ≈ 0 V | Recessive nếu $V_{diff}$ < 0,5 V |
| Dominant (0) | ≈ 3,5 V | ≈ 1,5 V | ≈ 2 V (1,5–3 V trên tải 60 Ω) | Dominant nếu $V_{diff}$ > 0,9 V |

- **Vì sao chịu nhiễu:** nhiễu cảm ứng lên cặp dây xoắn gần như bằng nhau ở hai dây; bộ thu chỉ đọc hiệu điện áp nên nhiễu đồng pha bị triệt. Dải đồng pha theo ISO 11898 là −2 V tới +7 V; nhiều transceiver chịu được ±12 V (ví dụ TCAN1044V).
- **Recessive không có ai lái:** điện áp về 2,5 V nhờ điện trở. Đây là lý do một bit 0 của bất kỳ nút nào cũng "thắng" (wired-AND).

**Điện trở đầu cuối.** 120 Ω ở **hai đầu vật lý** của bus (bằng trở kháng đặc tính của cáp xoắn): chống phản xạ và giúp bus xả nhanh từ dominant về recessive.

| Đo giữa CAN_H và CAN_L khi **tắt nguồn** | Nghĩa là |
|---|---|
| ≈ 60 Ω | Đúng: hai điện trở 120 Ω song song |
| ≈ 120 Ω | Thiếu một đầu cuối |
| ≈ 40 Ω | Thừa một điện trở (ba cái 120 Ω) |
| ≈ 0 Ω | Chập dây |
| Rất lớn | Hở mạch hoặc chưa gắn đầu cuối nào |

| Thiết kế dây | Quy tắc |
|---|---|
| Cấu trúc | Bus thẳng, đầu cuối ở hai đầu; tránh hình sao |
| Nhánh rẽ (stub) | ≤ 0,3 m ở 1 Mbit/s; tốc độ càng cao càng phải ngắn. CAN FD: cỡ cm, không phải cỡ m |
| Đầu cuối chia đôi | 2 × 60 Ω, điểm giữa nối 4,7 nF xuống đất: giảm phát xạ |
| Đất chung | Các nút phải chung đất tham chiếu (hoặc dùng transceiver cách ly như ISO1042) khi có động cơ công suất |
| Transceiver 3,3 V | SN65HVD230: nguồn 3–3,6 V, chỉ Classical CAN tới 1 Mbit/s |
| Transceiver 5 V, CAN FD | Với MCU 3,3 V phải chọn bản có chân VIO (I/O supply voltage pin): TJA1051T/3 (5 Mbit/s), TCAN1044V (8 Mbit/s), MCP2562FD (8 Mbit/s). Bản TJA1051 không có VIO dùng mức logic theo VCC (Voltage at the Common Collector) 5 V |

| Tốc độ | 1 Mbit/s | 500 kbit/s | 250 kbit/s | 100 kbit/s | 50 kbit/s |
|---|---|---|---|---|---|
| Chiều dài bus gợi ý (TI (Texas Instruments) SLLA270) | 40 m | 100 m | 200 m | 500 m | 1000 m |

Chiều dài bị giới hạn vì trong lúc phân xử, mọi nút phải thấy cùng một bit trước điểm lấy mẫu: trễ khứ hồi (dây khoảng 5 ns/m mỗi chiều, cộng trễ transceiver) phải nhỏ hơn đoạn PROP của bit (mục 5).

## 3. Phân xử không phá hủy

Bus hoạt động kiểu **wired-AND**: chỉ cần một nút phát 0 thì cả bus là 0. Khi bus rảnh, mọi nút muốn gửi cùng bắt đầu bằng SOF (Start of Frame) rồi phát ID từ bit cao nhất, **vừa phát vừa đọc lại bus**. Nút phát 1 mà đọc thấy 0 biết mình thua, lập tức thôi phát, chuyển sang nhận, rồi tự phát lại khi bus rảnh.

![Ba nút phân xử cùng lúc](images/can-arbitration.svg)

*Ba nút cùng bắt đầu. 0x24A thua ở bit ID3, 0x245 thua ở bit ID2; 0x241 (ID nhỏ nhất) phát tiếp như không có chuyện gì.*

| Hệ quả | Chi tiết |
|---|---|
| ID nhỏ hơn = ưu tiên cao hơn | Đặt ID theo độ khẩn: E-stop, đồng bộ thời gian ở ID nhỏ nhất |
| Không mất băng thông | Khác CSMA/CD (Carrier Sense Multiple Access / Collision Detection) của Ethernet cũ: khung thắng không bị hỏng, không phải gửi lại |
| Chuẩn thắng mở rộng | Cùng 11 bit đầu: khung chuẩn có IDE (Identifier Extension) = 0 nên thắng khung mở rộng |
| Data thắng Remote | Cùng ID: RTR (Remote Transmission Request) = 0 của data frame thắng RTR = 1 |
| Không được trùng ID | Hai nút cùng phát một ID đi qua được phân xử, rồi va nhau ở vùng dữ liệu và sinh Bit Error |
| Ưu tiên cố định | ID thấp luôn chờ khi ID cao chiếm bus liên tục ("babbling idiot"); cần giới hạn tần suất phát ở từng nút |
| Đảo ưu tiên trong nút | Hàng đợi TX (Transmit) kiểu FIFO (First In, First Out) đẩy khung ưu tiên thấp ra trước khung ưu tiên cao của cùng nút; dùng hàng đợi theo ID |

## 4. Cấu trúc khung

![Các trường của khung dữ liệu chuẩn](images/can-frame.svg)

| Trường | Bit | Ý nghĩa |
|---|---|---|
| SOF | 1 | Một bit dominant, mọi nút đồng bộ cứng theo cạnh này |
| ID | 11 | Nội dung và mức ưu tiên |
| RTR | 1 | 0 = data frame, 1 = remote frame |
| IDE | 1 | 0 = ID chuẩn, 1 = ID mở rộng |
| r0 | 1 | Dự trữ (dominant) |
| DLC (Data Length Code) | 4 | Số byte dữ liệu 0–8 (giá trị 9–15 vẫn là 8 byte ở Classical CAN) |
| Data | 0–64 | 0–8 byte |
| CRC | 15 | Đa thức $x^{15} + x^{14} + x^{10} + x^8 + x^7 + x^4 + x^3 + 1$ (0x4599) |
| CRC delimiter | 1 | Recessive |
| ACK (Acknowledge) slot | 1 | Bên phát gửi recessive; mọi nút nhận đúng ghi đè dominant |
| ACK delimiter | 1 | Recessive |
| EOF (End of Frame) | 7 | 7 bit recessive |
| IFS (Inter-Frame Space) | 3 | Khoảng nghỉ tối thiểu giữa hai khung |

**Khung mở rộng (2.0B)** sau 11 bit ID cơ sở có SRR (Substitute Remote Request) (recessive, thay chỗ RTR), IDE = 1, 18 bit ID mở rộng, RTR, r1, r0. Tổng 20 bit dài hơn khung chuẩn.

**Remote frame** yêu cầu nút khác gửi data frame cùng ID; DLC phải khớp với khung được yêu cầu. Hầu như không còn dùng trong thiết kế mới (CANopen khuyên tránh) và không tồn tại trong CAN FD.

**Bit stuffing.** Từ SOF tới hết CRC, sau 5 bit giống nhau liên tiếp, bên phát chèn 1 bit ngược lại; bên nhận tự bỏ đi. Mục đích: luôn có cạnh để các nút đồng bộ lại (CAN không có dây clock), và dành chuỗi 6 bit giống nhau làm **cờ lỗi**. Các trường cố định (CRC delimiter, ACK, EOF) không bị nhồi.

**CRC-15** có khoảng cách Hamming 6: phát hiện mọi tổ hợp tới 5 bit lỗi ngẫu nhiên và mọi lỗi cụm ngắn hơn 15 bit (theo đặc tả Bosch). Classical CAN có điểm yếu đã biết: bit nhồi bị lỗi có thể làm dịch khung và giảm khả năng này; CAN FD (ISO) sửa bằng trường đếm bit nhồi.

**ACK chỉ nói "có ít nhất một nút nhận đúng"**, kể cả nút đã lọc bỏ ID đó. ACK không chứng minh nút đích đã xử lý: cần giám sát timeout ở tầng ứng dụng (mục 13).

**Độ dài khung** (gồm IFS 3 bit; $n$ byte dữ liệu; nhồi bit xấu nhất theo Davis và cộng sự):

$$
\text{Chuẩn: } 8n + 47 + \left\lfloor\frac{8n + 33}{4}\right\rfloor, \qquad \text{Mở rộng: } 8n + 67 + \left\lfloor\frac{8n + 53}{4}\right\rfloor
$$

| Khung 8 byte | Không nhồi | Nhồi xấu nhất | Ở 125 kbit/s | Ở 500 kbit/s | Ở 1 Mbit/s |
|---|---|---|---|---|---|
| ID chuẩn | 111 bit | 135 bit | 888–1080 µs | 222–270 µs | 111–135 µs |
| ID mở rộng | 131 bit | 160 bit | 1048–1280 µs | 262–320 µs | 131–160 µs |

Hiệu suất: 64 bit dữ liệu trong 111–135 bit, tức 47–58%. Ở 500 kbit/s, tối đa khoảng 3700 khung 8 byte mỗi giây, thông lượng dữ liệu 237–288 kbit/s.

## 5. Bit timing và điểm lấy mẫu

![Một bit chia thành các time quantum](images/can-bittiming.svg)

$$
t_q = \frac{\mathrm{BRP}}{f_{CAN}}, \qquad \mathrm{NBT} = 1 + \underbrace{\mathrm{PROP} + \mathrm{PS1}}_{\mathrm{Seg1}} + \mathrm{PS2}\ \ [t_q], \qquad \text{bit rate} = \frac{f_{CAN}}{\mathrm{BRP}\cdot\mathrm{NBT}}, \qquad \mathrm{SP} = \frac{1 + \mathrm{Seg1}}{\mathrm{NBT}}
$$

| Đoạn | Vai trò |
|---|---|
| SYNC_SEG (1 tq) | Cạnh tín hiệu được mong đợi rơi vào đây |
| PROP_SEG | Bù trễ khứ hồi khi phân xử: $\ge 2(t_{dây} + t_{transceiver})$ |
| PHASE_SEG1, PHASE_SEG2 | Kéo dài PS1 (Phase Segment 1) hoặc rút ngắn PS2 (Phase Segment 2) để đồng bộ lại khi cạnh đến sớm hay muộn |
| SJW (Synchronization Jump Width) | Mức chỉnh tối đa mỗi lần đồng bộ lại; ≤ min(PS1, PS2) |
| Điểm lấy mẫu | Cuối PS1. Chọn theo mạng, xem bảng dưới |

| Mạng | Điểm lấy mẫu khuyến nghị | Lý do |
|---|---|---|
| CANopen, công nghiệp | 87,5% (dải 85–90%) | Lấy mẫu muộn cho phép bus dài nhất |
| Ô tô | Khoảng 80%, **không cao hơn** | Lấy mẫu sớm hơn thì bus ngắn hơn nhưng bền hơn (CiA (CAN in Automation), 2018) |

Không có một con số đúng cho mọi nơi: điều quan trọng là **mọi nút trên bus dùng cùng điểm lấy mẫu**.

**Đồng bộ.** Đồng bộ cứng ở cạnh SOF; sau đó đồng bộ lại ở mỗi cạnh recessive → dominant, chỉnh tối đa SJW. Bit nhồi bảo đảm có cạnh ít nhất mỗi 5 bit, nên sai lệch thạch anh tích lũy có giới hạn.

**Dung sai thạch anh** (mỗi nút, cả hai điều kiện):

$$
\Delta f \le \frac{\min(\mathrm{PS1}, \mathrm{PS2})}{2\,(13\,\mathrm{NBT} - \mathrm{PS2})}, \qquad \Delta f \le \frac{\mathrm{SJW}}{20\,\mathrm{NBT}}
$$

**Ví dụ số.** 80 tq/bit, PROP = 47, PS1 = 16, PS2 = 16, SJW = 16: Δf ≤ min(0,78%; 1,0%) = 0,78%. Với điểm lấy mẫu 87,5% (PS2 = SJW = 10) chỉ còn 0,49%: lấy mẫu càng muộn, dung sai càng hẹp. Đặc tả Bosch yêu cầu thạch anh cho toàn dải tốc độ; bộ cộng hưởng gốm chỉ nên dùng tới 125 kbit/s. Đừng dùng dao động RC (Resistor–Capacitor) nội.

**Ví dụ cấu hình STM32G4 FDCAN, kernel clock 80 MHz** (cùng prescaler cho hai pha và prescaler nhỏ nhất có thể, theo khuyến nghị CiA 601-3):

| Pha | Tốc độ | Prescaler | tq | NBT (Nominal Bit Time) | Seg1 | Seg2 | SJW | Điểm lấy mẫu |
|---|---|---|---|---|---|---|---|---|
| Nominal | 500 kbit/s | 2 | 25 ns | 80 | 63 | 16 | 16 | 80% |
| Data (FD) | 2 Mbit/s | 2 | 25 ns | 20 | 14 | 5 | 5 | 75% |

**STM32F446 bxCAN, APB1 (Advanced Peripheral Bus 1) 45 MHz, 500 kbit/s** (ví dụ trong Module 13): BRP (Baud Rate Prescaler) = 9, BS1 (Bit Segment 1) = 7, BS2 (Bit Segment 2) = 2 → 10 tq, điểm lấy mẫu 80%. Mạng CANopen cần khoảng 87,5% thì dùng BRP = 6 (15 tq), BS1 = 12, BS2 = 2 → 86,7%.

Có nhiều tq mỗi bit (16–25 hoặc hơn) thì chỉnh điểm lấy mẫu mịn hơn và SJW lớn hơn, nên chịu được sai lệch thạch anh tốt hơn.

## 6. Phát hiện lỗi và cô lập lỗi

| Loại lỗi | Ai phát hiện | Khi nào |
|---|---|---|
| Bit Error | Bên phát | Đọc lại khác bit vừa phát (trừ trong vùng phân xử và ACK slot) |
| Stuff Error | Bên nhận | 6 bit giống nhau liên tiếp ở vùng có nhồi bit |
| CRC Error | Bên nhận | CRC tính được khác CRC nhận được |
| Form Error | Bên nhận | Trường cố định (delimiter, EOF) không phải recessive |
| ACK Error | Bên phát | ACK slot vẫn recessive: không ai nhận đúng |

**Khung lỗi.** Nút phát hiện lỗi gửi cờ lỗi 6 bit (cố ý vi phạm luật nhồi bit để mọi nút khác cũng thấy lỗi), các nút khác chồng thêm cờ của mình (tổng 6–12 bit), rồi tới 8 bit delimiter recessive. Khung bị hỏng được **mọi nút** bỏ đi và bên phát tự gửi lại. Nhờ vậy dữ liệu nhất quán trên toàn bus.

![Ba trạng thái lỗi của một nút](images/can-errors.svg)

| Sự kiện | TEC (Transmit Error Counter) | REC |
|---|---|---|
| Bên phát phát hiện lỗi | +8 | |
| Bên nhận phát hiện lỗi | | +1 |
| Bên nhận thấy bit dominant ngay sau cờ lỗi của mình | | +8 |
| Phát thành công | −1 | |
| Nhận thành công | | −1 (nếu đang > 127 thì đặt về 119–127) |
| **Ngoại lệ:** đang Error Passive, lỗi ACK và không thấy dominant trong cờ lỗi bị động | Không tăng | |

| Trạng thái | Điều kiện | Hành vi |
|---|---|---|
| Error Active | TEC ≤ 127 và REC ≤ 127 | Bình thường; báo lỗi bằng cờ chủ động (6 bit dominant), phá khung trên bus |
| Error Passive | TEC > 127 hoặc REC > 127 | Cờ lỗi bị động (6 bit recessive): không phá khung của nút khác; phải chờ thêm 8 bit (suspend transmission) trước khi phát lại |
| Bus Off | TEC > 255 | Ngắt khỏi bus hoàn toàn; chỉ quay lại sau 128 lần thấy 11 bit recessive liên tiếp, và (tùy bộ điều khiển) phần mềm cho phép. FDCAN của STM32 đếm 129 lần |

Tỉ lệ +8/−1 nghĩa là một nút chỉ ổn định khi lỗi phát ít hơn khoảng 1 trên 8 khung. Nút hỏng tự rút khỏi bus thay vì làm sập cả mạng.

**Thử với một board đơn lẻ.** Không có nút nào ACK nên nút phát lên Error Passive (TEC = 128) rồi đứng ở đó, nhờ ngoại lệ trên, và phát lại mãi mãi, không bao giờ Bus Off. Muốn thử một mình thì dùng chế độ **loopback** (nội bộ hoặc ngoài) của bộ điều khiển, hoặc thêm một nút thứ hai.

**Khung quá tải (overload)** có dạng như khung lỗi nhưng nằm trong khoảng nghỉ, dùng để xin thêm thời gian; bộ điều khiển hiện đại gần như không chủ động phát.

## 7. CAN FD

| Khác biệt so với Classical CAN | Chi tiết |
|---|---|
| FDF (FD Format) (trước đây gọi EDL (Extended Data Length)) | Bit sau IDE: 1 = khung FD |
| RRS (Remote Request Substitution) thay RTR | Luôn dominant: CAN FD **không có** remote frame |
| BRS (Bit Rate Switch) | 1 = chuyển sang tốc độ dữ liệu ở điểm lấy mẫu của bit này |
| ESI (Error State Indicator) | Báo nút phát đang Error Active (0) hay Error Passive (1) |
| DLC 9–15 | 12, 16, 20, 24, 32, 48, 64 byte |
| CRC | 17 bit (≤ 16 byte) hoặc 21 bit (> 16 byte), tính cả bit nhồi |
| Stuff count (ISO) | 3 bit đếm số bit nhồi (mod 8) + parity; chữa điểm yếu CRC của Classical CAN |
| Nhồi bit cố định | Trong trường CRC: một bit nhồi cố định sau mỗi 4 bit |
| Pha dữ liệu | Từ BRS tới CRC delimiter; ACK và EOF quay về tốc độ nominal |

| DLC | 0–8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---|---|---|---|---|---|---|---|
| Byte dữ liệu | 0–8 | 12 | 16 | 20 | 24 | 32 | 48 | 64 |

![Thời gian khung và thông lượng dữ liệu theo kích thước payload](images/can-fd-throughput.svg)

| Khung | Ở 500 kbit/s + 2 Mbit/s | Ở 1 Mbit/s + 5 Mbit/s |
|---|---|---|
| FD 8 byte | 107–123 µs | 48–56 µs |
| FD 16 byte | 139–163 µs | 61–72 µs |
| FD 64 byte | 333–406 µs, dữ liệu 1,26–1,54 Mbit/s | 139–169 µs, dữ liệu 3,0–3,7 Mbit/s |
| So sánh: Classical 8 byte ở 500 kbit/s | 222–270 µs, dữ liệu 0,24–0,29 Mbit/s | |

**Bù trễ transceiver TDC (Transmitter Delay Compensation).** Ở pha dữ liệu nhanh, trễ vòng TX → bus → RX của transceiver (thường 100–250 ns) có thể dài hơn một bit (200 ns ở 5 Mbit/s). Bên phát khi đó không so sánh bit vừa phát với bit đang đọc mà với một **điểm lấy mẫu thứ cấp** dời đi theo trễ đo được. CiA 601-3 khuyên bật TDC khi tốc độ dữ liệu trên 1 Mbit/s, với prescaler pha dữ liệu bằng 1 hoặc 2. Trên STM32, vị trí lấy mẫu thứ cấp = trễ đo được + offset (TDCO (Transmitter Delay Compensation Offset), tính bằng chu kỳ kernel clock); đặt offset gần điểm lấy mẫu pha dữ liệu, ví dụ DataPrescaler × DataTimeSeg1. Tổng phải nhỏ hơn 6 bit dữ liệu và không quá 127 chu kỳ.

**Điểm lấy mẫu pha dữ liệu** độc lập với pha phân xử và không cần bù khứ hồi. CiA không đưa ra một con số chung: nó phụ thuộc độ bất đối xứng của bit trên mạng cụ thể. Giá trị 70–80% là điểm khởi đầu hay gặp; SAE (Society of Automotive Engineers) J2284-4 và J2284-5 định sẵn tham số cho 2 và 5 Mbit/s. Ở tốc độ dữ liệu cao, đối xứng cạnh lên/xuống của transceiver và chất lượng dây (nhánh rẽ, đầu cuối) quan trọng hơn chiều dài.

- **Không trộn nút Classical CAN thuần vào bus có khung FD.** Nút cũ thấy bit FDF là lỗi Form, phát cờ lỗi và phá mọi khung FD. Dùng transceiver/bộ điều khiển "FD-tolerant", tách bus, hoặc chỉ gửi khung Classical.
- **ISO CAN FD và non-ISO CAN FD** (bản Bosch đầu tiên, không có stuff count) không tương thích; chọn ISO.
- **CAN XL** (ISO 11898-1:2024) tăng dữ liệu tới 2048 byte, tách "ưu tiên" 11 bit khỏi trường chấp nhận 32 bit; muốn đạt 20 Mbit/s phải dùng transceiver CAN SIC XL.

## 8. Tải bus và thời gian đáp ứng

$$
U = \sum_i \frac{C_i}{T_i}
$$

với $C_i$ là thời gian khung xấu nhất, $T_i$ là chu kỳ. Giữ U dưới 50–70% để còn chỗ cho phát lại do lỗi và khung bất thường (chẩn đoán, cập nhật firmware).

**Thời gian đáp ứng xấu nhất** của khung $m$ (Davis, Burns, Bril, Lukkien 2007; không ngắt được khi đã phát):

$$
R_m = J_m + w_m + C_m, \qquad w_m = B_m + \sum_{k \in hp(m)}\left\lceil\frac{w_m + J_k + \tau_{bit}}{T_k}\right\rceil C_k
$$

$B_m$ là khung dài nhất có ưu tiên thấp hơn (đã chiếm bus thì không bị cắt ngang), $J$ là jitter xếp hàng, $\tau_{bit}$ là thời gian một bit. Lặp tới khi $w$ hội tụ.

**Ví dụ số.** 500 kbit/s, bốn khung 8 byte ($C$ = 270 µs) chu kỳ 1; 2; 5; 10 ms, không jitter. U = 48,6%. Thời gian đáp ứng xấu nhất: 540; 810; 1080; 1080 µs. Khung chu kỳ 1 ms vẫn có thể bị trễ 540 µs: chu kỳ ngắn không có nghĩa trễ ngắn.

**Ví dụ thiết kế (Project 09 Robot DCU (Distributed Control Unit)).** 16 khớp, mỗi khớp một lệnh và một trạng thái mỗi 1 ms (32 khung/ms):

| Phương án | Thời gian mỗi ms | Kết luận |
|---|---|---|
| Classical 8 byte, 1 Mbit/s | 32 × 135 µs = 4,32 ms | Không thể (432%) |
| FD 8 byte, 1 + 5 Mbit/s | 32 × 56 µs = 1,79 ms | Vẫn quá tải |
| FD: 1 khung lệnh 64 byte chung + 16 khung trạng thái 16 byte | 169 + 16 × 72 = 1,32 ms | Vẫn quá tải |
| Chia **hai bus**, mỗi bus 8 khớp: 1 lệnh 32 byte + 8 trạng thái 8 byte | 105 + 8 × 56 ≈ 0,55 ms | Khoảng 55% mỗi bus: được |

Bài học: tính tải **trước** khi chọn chu kỳ; gộp lệnh vào một khung quảng bá; giảm tần số trạng thái không quan trọng; tách bus khi cần.

## 9. Triển khai trên STM32

| | bxCAN (F1, F4, F7) | FDCAN (G4, H7, U5) |
|---|---|---|
| Giao thức | Classical CAN | Classical CAN và CAN FD |
| TX | 3 mailbox, ưu tiên theo ID hoặc theo thứ tự yêu cầu TXFP (Transmit FIFO Priority) | G4: 3 TX buffer, chế độ queue (theo ID) hoặc FIFO; H7: tới 32 |
| RX | 2 FIFO × 3 khung | G4: 2 FIFO × 3 khung (Message RAM (Random-Access Memory) cố định); H7: Message RAM cấu hình được |
| Bộ lọc | 14 hoặc 28 bank, mask hoặc danh sách | G4: 28 chuẩn + 8 mở rộng; kiểu range, dual ID, mask |
| Khung không khớp bộ lọc | Bỏ | **Mặc định nhận vào RX FIFO0** (global filter) |
| Thoát Bus Off | Tự động nếu bật ABOM (Automatic Bus-Off Management) | Phần cứng đặt CCCR (CC Control Register).INIT; phần mềm phải xóa INIT |

**Bộ lọc mask:** khung được nhận khi `(ID & mask) == (filter_id & mask)`. Ví dụ filter 0x120, mask 0x7F0 nhận 0x120–0x12F.

```c
/* STM32G4 FDCAN: 500 kbit/s nominal, 2 Mbit/s data, kernel clock 80 MHz */
/* Chưa biên dịch hay chạy trên board; tên hàm và hằng số đã đối chiếu với stm32g4xx_hal_fdcan.h */
hfdcan1.Init.ClockDivider         = FDCAN_CLOCK_DIV1;
hfdcan1.Init.FrameFormat          = FDCAN_FRAME_FD_BRS;
hfdcan1.Init.Mode                 = FDCAN_MODE_NORMAL;     /* thử một board: FDCAN_MODE_EXTERNAL_LOOPBACK */
hfdcan1.Init.AutoRetransmission   = ENABLE;
hfdcan1.Init.TransmitPause        = DISABLE;
hfdcan1.Init.ProtocolException    = DISABLE;
hfdcan1.Init.NominalPrescaler     = 2;  hfdcan1.Init.NominalTimeSeg1 = 63;
hfdcan1.Init.NominalTimeSeg2      = 16; hfdcan1.Init.NominalSyncJumpWidth = 16;
hfdcan1.Init.DataPrescaler        = 2;  hfdcan1.Init.DataTimeSeg1 = 14;
hfdcan1.Init.DataTimeSeg2         = 5;  hfdcan1.Init.DataSyncJumpWidth = 5;
hfdcan1.Init.StdFiltersNbr        = 1;  hfdcan1.Init.ExtFiltersNbr = 0;
hfdcan1.Init.TxFifoQueueMode      = FDCAN_TX_QUEUE_OPERATION; /* phát theo ID, tránh đảo ưu tiên */
HAL_FDCAN_Init(&hfdcan1);

FDCAN_FilterTypeDef f = {
    .IdType = FDCAN_STANDARD_ID, .FilterIndex = 0, .FilterType = FDCAN_FILTER_MASK,
    .FilterConfig = FDCAN_FILTER_TO_RXFIFO0, .FilterID1 = 0x120, .FilterID2 = 0x7F0 };
HAL_FDCAN_ConfigFilter(&hfdcan1, &f);
/* Không để mặc định "nhận tất cả": từ chối khung không khớp và remote frame */
HAL_FDCAN_ConfigGlobalFilter(&hfdcan1, FDCAN_REJECT, FDCAN_REJECT,
                             FDCAN_REJECT_REMOTE, FDCAN_REJECT_REMOTE);
/* Phải gọi trước HAL_FDCAN_Start, nếu không HAL trả HAL_ERROR */
HAL_FDCAN_ConfigTxDelayCompensation(&hfdcan1, 2 * 14, 0);
HAL_FDCAN_EnableTxDelayCompensation(&hfdcan1);
HAL_FDCAN_ActivateNotification(&hfdcan1, FDCAN_IT_RX_FIFO0_NEW_MESSAGE | FDCAN_IT_BUS_OFF, 0);
HAL_FDCAN_Start(&hfdcan1);

/* Bus Off: cho phép phục hồi, nhưng có đếm số lần và giãn thời gian thử lại */
void HAL_FDCAN_ErrorStatusCallback(FDCAN_HandleTypeDef *h, uint32_t its) {
    if (its & FDCAN_IT_BUS_OFF) { busoff_count++; request_busoff_recovery = 1; }
}
/* Trong task: if (request_busoff_recovery && backoff_elapsed()) CLEAR_BIT(h->Instance->CCCR, FDCAN_CCCR_INIT); */
```

- `HAL_FDCAN_AddMessageToTxFifoQ` trả lỗi khi 3 TX buffer đều đầy: luôn kiểm tra giá trị trả về và đếm số khung bị bỏ.
- Bộ đệm nhận phải đủ 64 byte khi bật CAN FD.
- Đọc TEC/REC (Transmit / Receive Error Counter) và trạng thái (`HAL_FDCAN_GetErrorCounters`, `HAL_FDCAN_GetProtocolStatus`) định kỳ và ghi log; đó là chỉ số sức khỏe bus.
- Chế độ silent (chỉ nghe, không ACK) dùng để cắm vào bus đang chạy mà không ảnh hưởng; DAR (Disable Automatic Retransmission) (tắt tự phát lại) cho lưu lượng kiểu "mới nhất mới có giá trị".
- Nucleo không có transceiver: cần thêm module transceiver và đầu cuối.

## 10. Giao thức tầng trên

**ISO-TP (ISO Transport Protocol, ISO 15765-2)** chở thông điệp dài hơn một khung:

| Loại khung | Byte PCI (Protocol Control Information) | Nội dung |
|---|---|---|
| Single Frame | `0L` | L ≤ 7 byte (Classical); FD tới 62 byte |
| First Frame | `1L LL` | Độ dài 12 bit (≤ 4095 byte), 6 byte dữ liệu đầu. Từ bản 2016: `10 00` + độ dài 32 bit cho thông điệp dài hơn |
| Consecutive Frame | `2N` | N = số thứ tự 0–F quay vòng, 7 byte dữ liệu |
| Flow Control | `3S BS STmin` | S: tiếp tục / chờ / tràn; BS (Block Size): số CF (Consecutive Frame) mỗi khối; STmin (Separation Time minimum): khoảng cách tối thiểu giữa các CF |

**Ví dụ số.** Một thông điệp 4095 byte cần 1 FF (First Frame) + 585 CF. Nạp firmware 256 kB qua Classical CAN 500 kbit/s mất khoảng 10 s ở tốc độ tối đa lý thuyết (khoảng 26 kB/s); qua CAN FD 500 k/2 M với khung 64 byte (63 byte dữ liệu mỗi CF) chỉ khoảng 1,7 s.

**UDS (Unified Diagnostic Services, ISO 14229)** chạy trên ISO-TP. Trả lời dương = SID (Service Identifier) + 0x40; trả lời âm = `7F SID NRC`.

| SID | Dịch vụ | | NRC (Negative Response Code) | Nghĩa |
|---|---|---|---|---|
| 0x10 | Đổi phiên chẩn đoán | | 0x11 | Không hỗ trợ dịch vụ |
| 0x11 | Reset ECU (Electronic Control Unit) | | 0x13 | Sai độ dài |
| 0x22 / 0x2E | Đọc / ghi DID (Data Identifier) | | 0x22 | Điều kiện chưa đúng |
| 0x27 | Security access (seed/key) | | 0x31 | Ngoài phạm vi |
| 0x31 | Routine control | | 0x33 | Chưa mở khóa bảo mật |
| 0x34 / 0x36 / 0x37 | Request download / Transfer data / Exit | | 0x35 | Key sai |
| 0x3E | Tester present (giữ phiên) | | 0x78 | Đang xử lý, chờ tiếp |

**OBD-II (On-Board Diagnostics, 2nd generation, SAE J1979)** trên CAN 500 kbit/s: hỏi chung ID 0x7DF, ECU trả lời 0x7E8–0x7EF. Ví dụ mode 01 PID 0x0C (vòng tua) = (256A + B)/4 rpm; PID 0x0D (tốc độ) = A km/h.

**SAE J1939** (xe tải, máy công trình, nông nghiệp; 250 hoặc 500 kbit/s) dùng ID 29 bit:

| Bit | 28–26 | 25 | 24 | 23–16 | 15–8 | 7–0 |
|---|---|---|---|---|---|---|
| Trường | Ưu tiên | EDP (Extended Data Page) (dự trữ) | DP (Data Page) | PF (PDU Format) | PS (PDU Specific) | Địa chỉ nguồn |

PGN (Parameter Group Number) = EDP, DP, PF, PS (PS chỉ thuộc PGN khi PF ≥ 240; khi PF < 240, PS là địa chỉ đích). **Ví dụ:** ID 0x0CF00400 = ưu tiên 3, PGN 0xF004 EEC1 (Electronic Engine Controller 1), nguồn 0x00; tốc độ động cơ ở byte 4–5, 0,125 rpm mỗi bit. Thông điệp dài tới 1785 byte qua giao thức truyền tải BAM/CMDT (Broadcast Announce Message / Connection Mode Data Transfer); địa chỉ nút được thương lượng bằng address claim.

**CANopen (CiA 301)**: COB-ID (Communication Object Identifier) 11 bit = mã chức năng 4 bit + node ID 7 bit (1–127):

| Đối tượng | COB-ID | | Đối tượng | COB-ID |
|---|---|---|---|---|
| NMT (Network Management) | 0x000 | | TPDO1 (Transmit Process Data Object 1) / RPDO1 (Receive Process Data Object 1) | 0x180 / 0x200 + ID |
| SYNC (Synchronization object) | 0x080 | | TPDO2 / RPDO2 | 0x280 / 0x300 + ID |
| EMCY (Emergency) | 0x080 + ID | | TPDO3–4 / RPDO3–4 | 0x380, 0x480 / 0x400, 0x500 + ID |
| TIME | 0x100 | | SDO (Service Data Object) (server → client / client → server) | 0x580 / 0x600 + ID |
| | | | Heartbeat | 0x700 + ID |

- **Từ điển đối tượng** (index 16 bit + subindex 8 bit) chứa mọi tham số: 0x1017 chu kỳ heartbeat, 0x1400/0x1600 tham số và ánh xạ RPDO, 0x1800/0x1A00 cho TPDO.
- **PDO** (Process Data Object) chở dữ liệu thời gian thực, không có giao thức (tới 8 byte); **SDO** đọc ghi từ điển kiểu hỏi–đáp (lệnh 0x40 đọc, 0x23/0x27/0x2B/0x2F ghi 4/3/2/1 byte, 0x80 hủy).
- **NMT:** Initialisation → Pre-operational → Operational ↔ Stopped. Lệnh `000# 01 nn` khởi động nút nn; heartbeat byte 0x05 = Operational, 0x7F = Pre-operational.
- **CiA 402** (driver động cơ, rất phổ biến trên robot): controlword 0x6040, statusword 0x6041, chế độ 0x6060, vận tốc đặt 0x60FF, vị trí thực 0x6064.

## 11. File DBC và thứ tự byte

```text
BO_ 256 EngineData: 8 ECU1
 SG_ EngineSpeed : 0|16@1+ (0.25,0) [0|16383.75] "rpm" Gateway
 SG_ CoolantTemp : 16|8@1+ (1,-40) [-40|215] "degC" Gateway
 SG_ Gear : 24|4@1+ (1,0) [0|15] "" Gateway
VAL_ 256 Gear 0 "P" 1 "R" 2 "N" 3 "D" ;
```

| Thành phần | Nghĩa |
|---|---|
| `BO_ 256 EngineData: 8 ECU1` | Khung ID 256 (0x100), 8 byte, nút phát ECU1; ID mở rộng được ghi kèm bit 31 (cộng 0x80000000) |
| `0\|16@1+` | Bit bắt đầu 0, dài 16 bit, `@1` = Intel (little-endian), `@0` = Motorola (big-endian); `+` không dấu, `-` có dấu |
| `(0.25,0)` | Giá trị vật lý = raw × 0,25 + 0 |
| `[min\|max]`, `"rpm"` | Phạm vi, đơn vị |
| `BU_`, `CM_`, `BA_` | Danh sách nút, chú thích, thuộc tính (ví dụ `GenMsgCycleTime`) |

$$
\text{Giá trị vật lý} = \text{raw} \times \text{factor} + \text{offset}
$$

**Ví dụ số.** Hai byte đầu là `10 27`. Intel 16 bit từ bit 0: raw = 0x2710 = 10000 → 2500 rpm. Nếu tín hiệu thực ra là Motorola: raw = 0x1027 = 4135 → 1033,75 rpm. Giá trị trông hợp lý nhưng sai: luôn kiểm tra thứ tự byte bằng một giá trị đã biết.

**Bit bắt đầu** của Intel là bit thấp nhất LSB (Least Significant Bit) của tín hiệu; của Motorola trong DBC (CAN Database) là bit cao nhất MSB (Most Significant Bit), đánh số theo kiểu "răng cưa" (bit 7 của byte 0 là bit 7, bit 0 của byte 1 là bit 8). Đây là nguồn lỗi phổ biến nhất khi viết bộ giải mã tay: dùng thư viện (cantools) thay vì tự tính.

## 12. Công cụ và quy trình gỡ lỗi

```bash
# Linux SocketCAN
sudo ip link set can0 type can bitrate 500000 sample-point 0.8 restart-ms 100
sudo ip link set can0 type can bitrate 500000 dbitrate 2000000 fd on     # CAN FD
sudo ip link set can0 up
ip -details -statistics link show can0    # trạng thái ERROR-ACTIVE/PASSIVE/BUS-OFF, berr-counter tx/rx
candump -td -x can0                       # in khung kèm thời gian tương đối và cờ
cansend can0 123#DEADBEEF                 # Classical
cansend can0 123##1DEADBEEF               # FD, cờ 1 = BRS
cangen can0 -g 1 -L 8                     # sinh tải giả
canbusload can0@500000 -r                 # đo tải bus
candump -l can0 ; canplayer -I candump-*.log   # ghi và phát lại
```

```python
import can, cantools
db  = cantools.database.load_file("vehicle.dbc")
bus = can.Bus(interface="socketcan", channel="can0", fd=True)
for msg in bus:
    try:
        print(hex(msg.arbitration_id), db.decode_message(msg.arbitration_id, msg.data))
    except KeyError:
        pass   # ID không có trong DBC
```

Công cụ thương mại: Vector (CANoe, CANalyzer, CANdb++), PEAK PCAN-USB, Kvaser. Miễn phí: SocketCAN, python-can, cantools, SavvyCAN, Wireshark (có bộ giải mã CAN).

**Gỡ lỗi từ dưới lên:**

| Bước | Đo gì | Bình thường |
|---|---|---|
| 1. Đầu cuối | Ohm kế giữa CAN_H–CAN_L, tắt nguồn | ≈ 60 Ω |
| 2. Điện áp tĩnh | Vôn kế khi bật nguồn, bus rảnh | Cả hai dây ≈ 2,5 V so với GND (Ground) |
| 3. Dạng sóng | Oscilloscope đo vi sai (hoặc hai kênh trừ nhau) | Cạnh sạch, không vọt lố hay rung kéo dài; 2 V khi dominant |
| 4. Bit rate, điểm lấy mẫu | Đo độ rộng bit ngắn nhất trên scope; so cấu hình mọi nút | Cùng bit rate và gần cùng điểm lấy mẫu |
| 5. Bộ đếm lỗi | TEC/REC, trạng thái, số khung lỗi | TEC, REC gần 0 và không tăng |
| 6. Bộ lọc | Khung có trên `candump` nhưng ứng dụng không thấy | Bộ lọc, FIFO, ngắt đã bật |
| 7. Giải mã | DBC, thứ tự byte, hệ số | Giá trị khớp phép đo thật |

| Triệu chứng | Nguyên nhân hay gặp |
|---|---|
| Không có ACK, TEC dừng ở 128 | Chỉ có một nút, nút kia chưa chạy, hoặc sai bit rate |
| Lỗi Stuff/Form thưa thớt | Sai điểm lấy mẫu giữa các nút, thạch anh lệch, dây dài |
| Lỗi tăng khi động cơ chạy | Nhiễu, đất chung kém; cần dây xoắn, cách ly, lọc chế độ chung |
| Chạy ở 125 k nhưng hỏng ở 1 M | Nhánh rẽ dài, thiếu đầu cuối, transceiver chậm |
| Thỉnh thoảng một khung "mất" | Tràn RX FIFO ở bên nhận (3 khung), không phải lỗi bus |

## 13. An toàn chức năng và bảo mật

- **CRC của CAN chỉ bảo vệ đường truyền.** Nó không phát hiện ECU phát bị treo (gửi lặp một giá trị cũ), dữ liệu sai từ phần mềm, hay khung đến từ nút giả mạo.
- **Bảo vệ đầu–cuối (E2E (End-to-End), AUTOSAR (AUTomotive Open System ARchitecture)):** thêm vào payload một **bộ đếm** (alive counter, thường 4 bit) và **checksum** (ví dụ CRC-8 SAE J1850, đa thức 0x1D) tính cả trên Data ID. Bên nhận kiểm: bộ đếm tăng đúng, CRC đúng, khung đến kịp.
- **Giám sát timeout:** mỗi khung chu kỳ có hạn chót, thường 2–5 lần chu kỳ; quá hạn thì vào trạng thái an toàn (dừng động cơ). Mất heartbeat là sự kiện an toàn, không chỉ là log.
- **Không có xác thực.** Ai cắm vào bus cũng gửi được mọi ID. Biện pháp: tách bus theo miền và đặt gateway có bộ lọc; AUTOSAR **SecOC** (Secure Onboard Communication) (MAC (Message Authentication Code) rút gọn + bộ đếm độ tươi); CAN XL có **CANsec**. Chẩn đoán phải khóa bằng security access và không dùng thuật toán seed/key tự chế.

## 14. Lỗi hay gặp

- **Thử một board mà không bật loopback.** Không có ACK, khung phát lại vô tận.
- **Gắn đầu cuối ở mọi nút, hoặc không gắn ở đâu.** Đo 60 Ω trước khi nghi phần mềm.
- **Dùng HSI (High-Speed Internal oscillator) làm clock cho CAN.** Lỗi chỉ xuất hiện khi nóng lên hoặc khi thêm nút.
- **Để mặc định FDCAN nhận mọi khung.** FIFO 3 phần tử tràn ngay khi bus đông.
- **TX kiểu FIFO cho khung có ưu tiên khác nhau.** Khung khẩn của chính nút bị kẹt sau khung không khẩn.
- **Coi ACK là xác nhận của nút đích.** Dùng phản hồi ở tầng ứng dụng và timeout.
- **Hai nút cùng phát một ID.** Bit Error ở vùng dữ liệu; mỗi ID chỉ có một nút phát.
- **Tính tải bằng 111 bit cho khung 8 byte.** Dùng 135 bit (nhồi bit xấu nhất) khi kiểm tra hạn chót.
- **Bỏ qua Bus Off.** Nút im lặng mãi; hoặc ngược lại, phục hồi ngay lập tức liên tục làm bus nhiễu thêm. Phục hồi có giới hạn và giãn thời gian.
- **Nhầm Intel và Motorola trong DBC.** Giá trị sai nhưng vẫn "trông hợp lý".
- **Cắm nút Classical vào bus có khung FD.** Phá mọi khung FD.

## Nguồn

**Đã mở và đối chiếu** (tháng 12/2026):

1. Robert Bosch GmbH, *CAN Specification Version 2.0*, 1991: <https://customdesignspros.github.io/wp-content/uploads/CAN-specification.pdf>. CRC-15, luật TEC/REC, ngoại lệ ACK, phục hồi Bus Off, yêu cầu thạch anh (mục 3, 4, 5, 6).
2. Texas Instruments, *SLLA270: Controller Area Network Physical Layer Requirements*, 2008: <https://www.ti.com/lit/an/slla270/slla270.pdf>. Chiều dài bus, nhánh rẽ, đầu cuối, dải đồng pha, trễ (mục 2, 5).
3. H. Zeltwanger, "Recommendation for the CAN FD bit-timing", *CAN Newsletter* 1/2018 (tóm tắt CiA 601-3): <https://www.can-cia.org/fileadmin/cia/documents/publications/cnlm/march_2018/18-1_p28_recommendation_for_the_canfd_bit-timing_holger_zeltwanger_cia.pdf>. Điểm lấy mẫu, prescaler, SJW, TDC (mục 5, 7).
4. CAN in Automation, *CAN FD – The basic idea*: <https://www.can-cia.org/can-knowledge/can-fd-the-basic-idea>; *CAN XL*: <https://www.can-cia.org/can-knowledge/can-xl>. Mục 7.
5. STMicroelectronics, *AN5348: Introduction to FDCAN peripherals for STM32 MCUs*: <https://www.st.com/resource/en/application_note/an5348-introduction-to-fdcan-peripherals-for-stm32-product-classes-stmicroelectronics.pdf>; *STM32G4 FDCAN* (tài liệu đào tạo): <https://www.st.com/resource/en/product_training/STM32G4-Peripheral-Flexible_Datarate_Controller_Area_Network_FDCAN.pdf>. Mục 7, 9.
6. STMicroelectronics, mã nguồn HAL STM32G4 FDCAN: <https://github.com/STMicroelectronics/stm32g4xx-hal-driver>; *How to recover from Bus-Off state with FDCAN on STM32 MCUs*: <https://community.st.com/stm32-mcus-60/how-to-recover-from-bus-off-state-with-fdcan-on-stm32-mcus-158678>. Mục 9.
7. Transceiver: NXP TJA1051 (datasheet Rev. 9): <https://www.nxp.com/docs/en/data-sheet/TJA1051.pdf>; TI TCAN1044V: <https://www.ti.com/product/TCAN1044V>; TI SN65HVD230: <https://www.ti.com/product/SN65HVD230>; TI ISO1042: <https://www.ti.com/product/ISO1042>. Mục 2.
8. Nguồn thứ cấp cho tầng trên: CSS Electronics, *J1939 Explained*: <https://www.csselectronics.com/pages/j1939-explained-simple-intro-tutorial> và *CANopen Explained*: <https://www.csselectronics.com/pages/canopen-tutorial-simple-intro>; Wikipedia, các bài *CANopen*, *ISO 15765-2*, *Unified Diagnostic Services*, *OBD-II PIDs*, *CAN FD*. Mục 7, 10.
9. Linux kernel documentation, *SocketCAN*: <https://docs.kernel.org/networking/can.html>. Mục 12.

**Tài liệu gốc để tra thêm, chưa mở được nội dung** (trả phí hoặc không tải được), nên đừng coi là đã đối chiếu:

10. ISO 11898-1 và 11898-2; CiA 301, 402, 601-3; ISO 15765-2; ISO 14229-1; SAE J1939, J1979, J2284; AUTOSAR E2E và SecOC (toàn bộ mục 13).
11. STMicroelectronics, *RM0440* (STM32G4) và *RM0390* (STM32F446). Mặc định "nhận khung không khớp vào FIFO0" hiện chỉ dựa vào diễn đàn ST.
12. R. I. Davis, A. Burns, R. J. Bril, J. J. Lukkien, "Controller Area Network (CAN) schedulability analysis: Refuted, revisited and revised", *Real-Time Systems* 35(3), 2007: <https://doi.org/10.1007/s11241-007-9012-7>. Mới xác nhận thông tin thư mục; công thức ở mục 4 và 8 chưa so với bản gốc.

**Khung nội dung:** Inside Embedded (Polezero), *Everything About CAN Bus | CAN Protocol Explained* (video, khoảng 1 giờ 10 phút): <https://www.youtube.com/watch?v=aAR7xyTaXIo>, dùng qua bản tóm tắt có mốc thời gian.
