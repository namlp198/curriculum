# 18. CAN bus chuyên sâu — Hiểu sâu qua thế giới thực (Xe tự hành AGV/AMR, Cánh tay Robot & Bộ điều khiển Servo)

> **Tài liệu đồng hành cùng:** [18-can-bus.md](../18-can-bus.md) (bản tóm tắt kỹ thuật để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một xe tự hành AGV/AMR** chạy trong nhà kho (mang bộ não STM32G4, 2 bộ điều khiển Servo bánh xe 48 V, pin BMS và nút dừng khẩn cấp E-stop) cùng **một cánh tay robot công nghiệp 16 khớp (Robot DCU)** cần trao đổi lệnh từng mili-giây. Mọi điện áp, bit timing, cơ chế phân xử hay bộ đếm lỗi của CAN đều đang bảo vệ chiếc xe đó khỏi nhiễu động cơ và va chạm vật lý mỗi giây.

---

## 1. Mô hình và kiến trúc: Vì sao Robot & Ô tô bỏ UART/I²C để chọn CAN?

Nếu nối 5 bo mạch trên xe AGV bằng UART, bạn phải kéo hàng chục sợi dây điểm–điểm chằng chịt; dùng SPI hay I²C thì dây dài quá 1 mét là tín hiệu méo sạch trước nhiễu từ biến tần động cơ 48 V. **CAN (Controller Area Network)** giải quyết gọn gàng bằng **một cặp dây xoắn duy nhất** nối xuyên suốt cả thân xe.

![Mạng CAN thực tế trên xe tự hành AGV/AMR và đo điện trở đầu cuối](images/can-real-topology.svg)

### Ba mảnh ghép của một nút CAN thực tế
Mỗi thiết bị trên xe AGV (ví dụ Driver Servo bánh trái) luôn có đúng 3 lớp:
1. **MCU (vi điều khiển):** Chạy vòng lặp PID điều khiển tốc độ bánh xe.
2. **Bộ điều khiển CAN (tích hợp trong MCU, như bxCAN/FDCAN trên STM32):** Tự động lo đóng khung, phân xử, tính CRC, đếm lỗi và lọc ID bằng phần cứng — CPU không phải canh từng bit.
3. **Transceiver (như TJA1051T/3, TCAN1044V, ISO1042):** Đổi mức logic TX/RX 3,3 V thành cặp điện áp vi sai `CAN_H`/`CAN_L` đủ khỏe để đi hàng chục mét qua môi trường đầy nhiễu.

### Tư duy cốt lõi: ID là *nội dung*, không phải *địa chỉ*
- Khác với I²C hay Ethernet (gửi "đến địa chỉ số 5"), mạng CAN **phát quảng bá (broadcast)** mọi khung ra cả dây.
- ID nói cho cả xe biết **"gói tin này là gì"** (ví dụ `0x001` là E-stop, `0x181` là tốc độ bánh trái, `0x501` là % pin BMS) và đồng thời là **độ ưu tiên** của gói tin đó.
- Driver Servo bánh trái chỉ cần cài **bộ lọc chấp nhận (acceptance filter)** trong phần cứng để bắt đúng khung lệnh của nó và bỏ qua khung % pin — CPU không bị ngắt vô ích.

### Tiến hóa qua 3 thế hệ trên dây chuyền thực tế
| Phiên bản | Dữ liệu / khung | Tốc độ tối đa | Khi nào dùng ngoài đời thực? |
|---|---|---|---|
| **Classical CAN (2.0A/2.0B)** | 0–8 byte | 1 Mbit/s | Đủ gọn cho AGV 2–4 bánh, BMS, nút E-stop, CANopen truyền thống (ID 11 bit hoặc 29 bit). |
| **CAN FD (ISO 11898-1:2015)** | Tới **64 byte** | Phân xử ≤ 1 Mbit/s; dữ liệu **2–5 Mbit/s** (tới 8) | Cánh tay robot nhiều khớp, nạp firmware nhanh, gói lệnh gom nhiều trục trong 1 khung. |
| **CAN XL (ISO 11898-1:2024)** | Tới **2048 byte** | Tới **20 Mbit/s** (với transceiver SIC XL) | Xương sống xe thế hệ mới, có thể chở nguyên khung Ethernet bên trong. |

---

## 2. Lớp vật lý: Miễn nhiễm nhiễu động cơ & "Bác sĩ Ohm kế"

![Mức điện áp CAN_H, CAN_L và hiệu điện áp](../images/can-levels.svg)

### 2.1. Vì sao cặp dây xoắn vi sai chịu được nhiễu PWM 48 V?
Khi hai động cơ Servo trên AGV tăng tốc, dòng điện hàng chục Ampe đóng cắt PWM liên tục tạo ra xung nhiễu điện từ +3 V cảm ứng lên bó dây chạy sát khung sắt.

![Vì sao cặp dây xoắn vi sai CAN_H/CAN_L miễn nhiễm nhiễu động cơ Servo](images/can-real-differential.svg)

- **Bí quyết nằm ở phép trừ:** Vì hai dây `CAN_H` và `CAN_L` được **xoắn chặt vào nhau**, xung nhiễu +3 V đánh vào cả hai dây gần như y hệt nhau.
- Khi phát bit **Dominant (0)**: `CAN_H ≈ 3,5 V`, `CAN_L ≈ 1,5 V` → hiệu điện áp $V_{\text{diff}} = 3{,}5 - 1{,}5 = 2{,}0\text{ V}$.
- Lúc xung nhiễu +3 V ập tới: `CAN_H` vọt lên $6{,}5\text{ V}$, `CAN_L` vọt lên $4{,}5\text{ V}$ → bộ thu chỉ đọc hiệu điện áp $V_{\text{diff}} = 6{,}5 - 4{,}5 = 2{,}0\text{ V}$ (**nhiễu đồng pha tự triệt tiêu hoàn toàn!**).
- Dải đồng pha chuẩn ISO 11898 là −2 V tới +7 V (các chip đời mới như `TCAN1044V` chịu tới ±12 V).
- **Ngưỡng nhận dạng:** $V_{\text{diff}} < 0{,}5\text{ V}$ là **Recessive (1)** (không ai lái, hai dây thả nổi về ≈ 2,5 V nhờ điện trở); $V_{\text{diff}} > 0{,}9\text{ V}$ là **Dominant (0)**. Chính vì trạng thái 1 "thả nổi" nên chỉ cần **một** nút kéo dây xuống trạng thái 0 là cả bus thành 0 (logic **wired-AND**).

### 2.2. Điện trở đầu cuối 120 Ω & Chẩn đoán nhanh khi tắt nguồn
Cáp xoắn đôi có trở kháng đặc tính 120 Ω. Nếu không gắn đúng **hai điện trở 120 Ω ở hai đầu xa nhất** của bus, sóng điện áp chạy tới cuối dây sẽ bật ngược lại (phản xạ sóng) làm méo bit ở tốc độ cao, đồng thời bus xả chậm từ 0 về 1.

Trước khi mở code ra gỡ lỗi, kỹ sư luôn **tắt nguồn AGV** và đặt Ohm kế giữa `CAN_H` – `CAN_L`:
- **≈ 60 Ω:** Chuẩn ($120\text{ }\Omega \parallel 120\text{ }\Omega = 60\text{ }\Omega$).
- **≈ 120 Ω:** Quên gắn một đầu cuối.
- **≈ 40 Ω:** Gắn thừa thành ba điện trở 120 Ω (hay gặp khi mua module nào cũng có sẵn jumper 120 Ω mà quên rút ra!).
- **≈ 0 Ω:** Chập dây `CAN_H` – `CAN_L`.
- **Rất lớn ($\infty$):** Đứt dây hoặc chưa gắn đầu cuối nào.

### 2.3. Quy tắc đi dây, chọn Transceiver và giới hạn chiều dài
- **Cấu trúc đường thẳng, tránh hình sao:** Nhánh rẽ (stub) từ trục chính vào nút phải **≤ 0,3 m ở 1 Mbit/s**; với CAN FD tốc độ cao, nhánh rẽ chỉ tính bằng **vài cm**.
- **Đầu cuối chia đôi (Split termination):** Dùng $2 \times 60\text{ }\Omega$ nối tụ $4{,}7\text{ nF}$ ở điểm giữa xuống đất giúp lọc nhiễu phát xạ RF cực tốt.
- **Đất chung & Cách ly:** Động cơ công suất lớn kéo lệch điện áp GND giữa khung trước và khung sau → dùng transceiver cách ly như `ISO1042` để bảo vệ MCU.
- **Chọn đúng Transceiver theo nguồn MCU:** MCU 3,3 V chạy CAN FD phải chọn chip 5 V có chân **VIO** (`TJA1051T/3` tới 5 Mbit/s, `TCAN1044V` hoặc `MCP2562FD` tới 8 Mbit/s). `SN65HVD230` (3,3 V) chỉ chạy Classical CAN tới 1 Mbit/s.
- **Chiều dài tối đa theo tốc độ (TI SLLA270):** 1 Mbit/s → **40 m**; 500 kbit/s → **100 m**; 250 kbit/s → **200 m**; 100 kbit/s → **500 m**; 50 kbit/s → **1000 m**. Lý do: trong lúc phân xử, tín hiệu phải kịp chạy đi và chạy về dọc chiều dài dây (~5 ns/m mỗi chiều) cộng trễ transceiver trước khi tới điểm lấy mẫu!

---

## 3. Phân xử không phá hủy: Khi E-stop, Servo và BMS nói cùng một micro-giây

Trên Ethernet cũ (CSMA/CD), hai máy nói cùng lúc là đụng độ, hỏng sạch dữ liệu của cả hai rồi phải chờ ngẫu nhiên để gửi lại — hoàn toàn không chấp nhận được trên xe tự hành đang lao tới vật cản.

![Ba nút phân xử cùng lúc](../images/can-arbitration.svg)

![Phân xử không phá hủy trên AGV: E-stop thắng tuyệt đối](images/can-real-arbitration-agv.svg)

Hãy nhìn tình huống thật trên AGV: đúng lúc $t = 0$, cả 3 nút thấy bus rảnh và cùng tung bit SOF:
- **Nút E-stop (`0x001`):** `000 0000 0001`
- **Servo bánh trái (`0x181`):** `001 1000 0001`
- **Pin BMS (`0x501`):** `101 0000 0001`

Mỗi nút **vừa phát bit ra vừa đọc ngược lại dây bus**:
1. Ở bit cao nhất `ID10`: BMS phát `1` (recessive), nhưng E-stop và Servo phát `0` (dominant) nên dây bus thành `0`. BMS nhận ra ngay *"có người quan trọng hơn mình đang nói"* → lập tức ngậm miệng chuyển sang chế độ **nghe**.
2. Ở bit `ID8`: Servo phát `1`, E-stop phát `0` → Servo thua và lặng lẽ chuyển sang **nghe**.
3. **Kết quả thần kỳ:** Khung E-stop (`0x001`) đi thẳng một mạch tới đích với **0 µs bị hỏng, 0% băng thông lãng phí**! Servo và BMS tự động phát lại ngay khi E-stop nói xong.

### Năm hệ quả thực chiến phải nhớ
- **ID càng nhỏ, ưu tiên càng cao:** Đặt E-stop và SYNC ở đầu bảng (`0x000`–`0x080`), dữ liệu chẩn đoán/pin ở cuối bảng (`0x500`–`0x7FF`).
- **Chuẩn thắng mở rộng & Data thắng Remote:** Cùng 11 bit đầu, khung chuẩn có `IDE = 0` thắng khung mở rộng (`IDE = 1`); khung dữ liệu có `RTR = 0` thắng khung yêu cầu (`RTR = 1`).
- **Tuyệt đối không hai nút dùng chung một ID:** Cả hai sẽ đi qua phân xử trót lọt, rồi đến vùng Data hai bên phát bit ngược nhau → sinh **Bit Error** phá nát cả bus!
- **Chống "kẻ nói nhảm" (babbling idiot):** Một nút ID nhỏ bị lỗi phần mềm phát liên tục sẽ khiến mọi nút ID lớn bị bỏ đói vĩnh viễn → luôn giới hạn tần suất phát.
- **Tránh đảo ưu tiên bên trong chính MCU:** Nếu cấu hình hàng đợi TX kiểu **FIFO** (ai vào trước phát trước), khung pin BMS xếp trước sẽ chặn luôn khung E-stop của chính MCU đó. Luôn dùng hàng đợi ưu tiên theo ID (**TX Queue**).

---

## 4. Cấu trúc khung: Nhồi bit, CRC-15 và cái bẫy của bit ACK

![Các trường của khung dữ liệu chuẩn](../images/can-frame.svg)

Một khung CAN chuẩn 11 bit giống như một toa tàu được đóng gói cực kỳ chặt chẽ:
- **SOF (1 bit `0`):** Còi hiệu để mọi nút trên AGV đồng bộ cứng đồng hồ.
- **ID (11 bit) + RTR (1) + IDE (1) + r0 (1) + DLC (4 bit):** Phần đầu phân xử và khai báo số byte dữ liệu (0–8 byte ở Classical CAN). *(Khung mở rộng 2.0B thêm 18 bit ID nữa → dài hơn đúng 20 bit).*
- **Data (0–64 bit):** 0–8 byte payload thật.
- **CRC (15 bit) + CRC delimiter (1 bit `1`):** Đa thức `0x4599` có khoảng cách Hamming = 6 (phát hiện mọi tổ hợp tới 5 bit lỗi ngẫu nhiên và mọi cụm lỗi ngắn hơn 15 bit).
- **ACK slot (1 bit) + ACK delimiter (1 bit `1`) + EOF (7 bit `1`) + IFS (3 bit `1`):** Xác nhận vật lý và khoảng nghỉ tối thiểu giữa hai khung.

### Ba cơ chế sâu sắc ẩn trong khung truyền
1. **Bit stuffing (Nhồi bit):** CAN không có dây clock riêng. Nếu dữ liệu toàn số `0` kéo dài 64 bit, đồng hồ hai nút sẽ trôi lệch nhau. Luật CAN: từ SOF đến hết CRC, cứ thấy **5 bit giống nhau liên tiếp**, bên phát tự chèn **1 bit đảo ngược** (bên nhận tự gỡ ra). Lợi ích kép: (a) luôn có cạnh chuyển mức để đồng bộ lại; (b) chuỗi **6 bit giống nhau liên tiếp** trở thành ký hiệu bất hợp pháp dành riêng cho **Cờ lỗi**!
2. **Hiểu đúng về bit ACK:** Bên phát thả nổi bit `1` ở ACK slot; **bất kỳ nút nào** trên dây nhận đúng CRC đều kéo bit này xuống `0` — kể cả khi nút đó có bộ lọc bỏ qua ID này! Vì vậy ACK chỉ chứng minh *"dây dẫn không đứt và có ít nhất một nút khác đang bật"*, **KHÔNG** chứng minh Driver Servo đã thực thi lệnh. Muốn chắc chắn, phải có phản hồi và timeout ở tầng ứng dụng.
3. **Độ dài khung thật sự khi tính tải bus (phải tính nhồi bit xấu nhất!):**
   $$\text{Chuẩn: } 8n + 47 + \left\lfloor\frac{8n + 33}{4}\right\rfloor, \qquad \text{Mở rộng: } 8n + 67 + \left\lfloor\frac{8n + 53}{4}\right\rfloor$$
   - Một khung 8 byte chuẩn bình thường dài **111 bit**, nhưng khi rơi vào mẫu bit xấu nhất bị nhồi tối đa sẽ phình ra tới **135 bit**!
   - Ở **500 kbit/s**, 1 khung 8 byte tốn **222–270 µs** → tối đa chỉ truyền được khoảng **3700 khung/giây** (thông lượng dữ liệu thực tế chỉ 47–58%, tức 237–288 kbit/s). Ở **1 Mbit/s**, tốn **111–135 µs**.

---

## 5. Bit timing và điểm lấy mẫu: Đồng bộ hàng chục nút không cần dây Clock

![Một bit chia thành các time quantum](../images/can-bittiming.svg)

Mỗi bit CAN không phải là một khối đặc mà được chia thành nhiều bước nhỏ gọi là **Time Quantum ($t_q$)**, chia làm 4 đoạn:
$$t_q = \frac{\mathrm{BRP}}{f_{\text{CAN}}}, \qquad \mathrm{NBT} = 1 + \underbrace{\mathrm{PROP} + \mathrm{PS1}}_{\mathrm{Seg1}} + \mathrm{PS2}\ [t_q], \qquad \text{bit rate} = \frac{f_{\text{CAN}}}{\mathrm{BRP}\cdot\mathrm{NBT}}, \qquad \mathrm{SP} = \frac{1 + \mathrm{Seg1}}{\mathrm{NBT}}$$

- **`SYNC_SEG` (1 $t_q$):** Điểm hẹn nơi cạnh tín hiệu được kỳ vọng xuất hiện.
- **`PROP_SEG`:** Thời gian "chờ sóng chạy hết chiều dài dây và quay về" ($\ge 2(t_{\text{dây}} + t_{\text{transceiver}})$) để phân xử chính xác.
- **`PS1` & `PS2`:** Hai "lò xo co giãn". Nếu đồng hồ nút gửi chạy nhanh hơn hoặc chậm hơn một chút, bộ điều khiển tự kéo dài `PS1` hoặc rút ngắn `PS2` (tối đa bằng **`SJW`** — Synchronization Jump Width) ở mỗi cạnh `1 → 0` để bắt kịp nhịp.
- **Điểm lấy mẫu (Sample Point — SP):** Nằm ngay cuối `PS1`, là khoảnh khắc bộ thu "chụp ảnh" điện áp dây để chốt bit là 0 hay 1.

### Chọn điểm lấy mẫu & Bài học đắt giá về thạch anh
- **CANopen / Công nghiệp:** Chuẩn **87,5%** (lấy mẫu muộn để bù được dây dài hàng trăm mét).
- **Ô tô:** Khoảng **80%**, không cao hơn (bền bỉ hơn trước độ lệch đồng hồ).
- **Quy tắc vàng:** Mọi nút trên cùng bus phải dùng **cùng (hoặc rất gần cùng) điểm lấy mẫu**.
- **Tại sao cấm dùng dao động RC nội (HSI) cho CAN?** Công thức dung sai thạch anh:
  $$\Delta f \le \frac{\min(\mathrm{PS1}, \mathrm{PS2})}{2\,(13\,\mathrm{NBT} - \mathrm{PS2})}, \qquad \Delta f \le \frac{\mathrm{SJW}}{20\,\mathrm{NBT}}$$
  Với 80 $t_q$/bit ở điểm lấy mẫu 80% ($\mathrm{PS1}=\mathrm{PS2}=\mathrm{SJW}=16$), dung sai tối đa chỉ là **0,78%**; đẩy lên 87,5% ($\mathrm{PS2}=10$) dung sai tụt xuống còn **0,49%**. Trong khi đó, RC nội (HSI) của MCU sai lệch tới ±1% đến ±2% khi bo mạch nóng lên gần động cơ! Dùng HSI sẽ gặp căn bệnh kinh điển: *"chạy trên bàn mát rượi thì ngon, lắp vào AGV chạy 15 phút nóng máy là rớt mạng liên tục"*. Luôn dùng **thạch anh (crystal)**!

**Ví dụ cấu hình thực tế trên STM32:**
- **STM32G4 FDCAN (kernel clock 80 MHz):** Nominal 500 kbit/s dùng `Prescaler=2` ($t_q = 25\text{ ns}$), `Seg1=63`, `Seg2=16`, `SJW=16` → 80 $t_q$, SP = **80%**. Pha Data FD 2 Mbit/s giữ nguyên `Prescaler=2`, `Seg1=14`, `Seg2=5`, `SJW=5` → 20 $t_q$, SP = **75%**.
- **STM32F446 bxCAN (APB1 45 MHz, 500 kbit/s):** Muốn SP = 80% dùng `BRP=9, BS1=7, BS2=2` (10 $t_q$). Muốn nối mạng CANopen (~87,5%) đổi sang `BRP=6, BS1=12, BS2=2` (15 $t_q$, SP = **86,7%**).

---

## 6. Phát hiện lỗi và cô lập lỗi: Cơ chế "tự cách ly" cứu sống cả hệ thống

CAN sở hữu 5 lớp lưới phát hiện lỗi tự động bằng phần cứng: **Bit Error** (phát ra nhưng đọc lại khác), **Stuff Error** (thấy 6 bit giống nhau liên tiếp), **CRC Error**, **Form Error** (delimiter/EOF không phải `1`), và **ACK Error** (không ai xác nhận).

Khi bất kỳ nút nào phát hiện lỗi, nó lập tức tung **Cờ lỗi (6 bit cố ý vi phạm luật nhồi bit)** để phá hủy khung hỏng đó trên toàn mạng — đảm bảo tính nhất quán tuyệt đối (hoặc mọi nút đều nhận dữ liệu đúng, hoặc mọi nút đều vứt bỏ và bên phát tự gửi lại).

![Ba trạng thái lỗi của một nút](../images/can-errors.svg)

### Cơ chế bộ đếm TEC / REC: Tỉ lệ khắc nghiệt +8 / −1
Mỗi nút tự giữ 2 bộ đếm **TEC** (lỗi phát) và **REC** (lỗi nhận):
- Phát lỗi: **TEC +8**; phát thành công: **TEC −1**. (Tỉ lệ này có nghĩa là chỉ cần tỉ lệ lỗi vượt quá 1/8 khung, nút đó sẽ bị "tăng án" rất nhanh!).
- **Error Active (`TEC ≤ 127` và `REC ≤ 127`):** Khỏe mạnh. Báo lỗi bằng 6 bit `0` (chủ động phá khung hỏng).
- **Error Passive (`TEC > 127` hoặc `REC > 127`):** Bắt đầu nghi ngờ bản thân bị lỗi. Chỉ được báo lỗi bằng 6 bit `1` (bị động — không làm ảnh hưởng các nút khỏe khác) và phải chờ thêm 8 bit trước khi phát lại.
- **Bus Off (`TEC > 255`):** Chính thức bị **ngắt hoàn toàn khỏi bus** để không làm sập cả chiếc xe AGV! Muốn quay lại phải nghe đủ 128 lần chuỗi 11 bit `1` liên tiếp (STM32 FDCAN đếm 129 lần) và phần mềm cho phép phục hồi.

> **Bí ẩn "Test 1 board duy nhất trên bàn" được giải đáp:** Khi bạn chỉ cắm 1 board STM32 không nối với ai, không có ai trả ACK → mỗi lần gửi bị ACK Error → TEC tăng vọt lên 128 và vào **Error Passive**. Nhờ ngoại lệ đặc biệt của chuẩn Bosch (đang Error Passive mà chỉ gặp ACK Error thì không tăng TEC nữa), board sẽ **đứng yên ở TEC = 128 và phát lại khung đó vô tận mà không bao giờ Bus Off**! Muốn test 1 board, bắt buộc bật chế độ **Loopback** (`FDCAN_MODE_EXTERNAL_LOOPBACK`).

---

## 7. CAN FD: Tăng tốc "chuyển số" & Bù trễ Transceiver (TDC)

Classical CAN chỉ chở tối đa 8 byte ở 1 Mbit/s — quá chật chội khi cánh tay robot 16 khớp cần nhận lệnh vị trí + vận tốc + mô-men mỗi mili-giây. **CAN FD** giải quyết cực thông minh: giữ tốc độ chậm (500 kbit/s hoặc 1 Mbit/s) ở đầu khung để phân xử an toàn trên dây dài, rồi ngay tại bit **`BRS = 1`** (Bit Rate Switch), nút thắng phân xử **đạp ga chuyển sang tốc độ 2–5 Mbit/s** để tống tới **64 byte** dữ liệu (DLC 9–15 tương ứng 12, 16, 20, 24, 32, 48, 64 byte), sau đó phanh về tốc độ thường ở `CRC delimiter` để nhận ACK!

![Thời gian khung và thông lượng dữ liệu theo kích thước payload](../images/can-fd-throughput.svg)

![CAN FD tăng tốc pha dữ liệu và cơ chế bù trễ Transceiver TDC](images/can-real-fd-tdc.svg)

### Con số thực tế ấn tượng
- Classical 8 byte ở 500 kbit/s: **222–270 µs** (dữ liệu 0,24–0,29 Mbit/s).
- CAN FD 8 byte ở 500 kbit/s + 2 Mbit/s: chỉ còn **107–123 µs** (nhanh hơn gấp đôi).
- CAN FD **64 byte** ở 1 Mbit/s + 5 Mbit/s: chỉ tốn **139–169 µs**, thông lượng dữ liệu thực đạt **3,0–3,7 Mbit/s** — cao gấp hơn **10 lần** Classical CAN!
- ISO CAN FD còn nâng cấp **CRC lên 17 bit (≤ 16 B) hoặc 21 bit (> 16 B)** kèm 3 bit đếm bit nhồi (**stuff count**) + parity để vá triệt để điểm yếu dịch khung của Classical CAN.

### Cơ chế sống còn ở tốc độ > 1 Mbit/s: Bù trễ TDC (Transmitter Delay Compensation)
Ở pha dữ liệu **5 Mbit/s**, một bit chỉ dài đúng **200 ns**. Trong khi đó, thời gian tín hiệu đi từ chân TX của MCU → qua chip Transceiver → ra dây → vòng ngược về chân RX đã tốn **100–250 ns** (dài gần bằng hoặc hơn 1 bit!).
- Nếu MCU vẫn kiểm tra Bit Error ở điểm lấy mẫu thông thường, nó sẽ đọc trúng **bit cũ của chu kỳ trước** và tự báo Bit Error phá khung của chính mình!
- **Giải pháp TDC:** Phần cứng tự đo thời gian trễ vòng thực tế ở cạnh chuyển mức, rồi đặt **điểm lấy mẫu thứ cấp (SSP)** tại `trễ đo được + TDCO` (trên STM32 đặt `TDCO = DataPrescaler × DataTimeSeg1`). CiA 601-3 khuyến nghị bật TDC bất cứ khi nào tốc độ pha dữ liệu **> 1 Mbit/s**.

> **Cảnh báo đỏ:** Tuyệt đối **không cắm nút Classical CAN thuần** vào bus có chạy khung CAN FD. Nút cũ gặp bit `FDF = 1` sẽ tưởng là lỗi Form và tung cờ lỗi phá nát mọi khung FD trên mạng! Ngoài ra luôn chọn chuẩn **ISO CAN FD** (tránh non-ISO đời đầu không có stuff count).

---

## 8. Tải bus và thời gian đáp ứng: Bài toán thực chiến Robot DCU 16 khớp

Đừng bao giờ cắm dây rồi mới đoán xem bus có kịp hay không. Công thức tải bus:
$$U = \sum_i \frac{C_i}{T_i}$$
với $C_i$ là **thời gian khung nhồi bit xấu nhất** và $T_i$ là chu kỳ phát. Kỹ sư luôn giữ **$U < 50\text{–}70\%$** để chừa không gian cho phát lại khi gặp nhiễu và các gói chẩn đoán/cập nhật firmware.

![Thiết kế tải bus cho Robot DCU 16 khớp](images/can-real-busload-dcu.svg)

### Bài toán thiết kế thật (Project 09 — Robot DCU 16 khớp)
Yêu cầu: 16 khớp servo, mỗi khớp cần **1 khung lệnh + 1 khung trạng thái mỗi 1 ms** (32 khung/ms):
1. **Classical 8 byte @ 1 Mbit/s:** $32 \times 135\text{ }\mu\text{s} = 4{,}32\text{ ms}$ → tải **432%** (bất khả thi!).
2. **CAN FD 8 byte @ 1 + 5 Mbit/s:** $32 \times 56\text{ }\mu\text{s} = 1{,}79\text{ ms}$ → tải **179%** (vẫn quá tải!).
3. **Gộp lệnh vào 1 khung FD 64 byte + 16 khung trạng thái 16 byte:** $169 + 16 \times 72 = 1{,}32\text{ ms}$ → tải **132%** (vẫn quá tải!).
4. **Chia làm 2 bus CAN FD độc lập (mỗi bus 8 khớp):** 1 khung lệnh 32 byte chung + 8 khung trạng thái 8 byte = $105 + 8 \times 56 \approx 0{,}55\text{ ms}$ → tải **55% mỗi bus — ĐẠT CHUẨN!**

### Hiểu bản chất Thời gian đáp ứng xấu nhất (Davis et al. 2007)
$$R_m = J_m + w_m + C_m, \qquad w_m = B_m + \sum_{k \in hp(m)}\left\lceil\frac{w_m + J_k + \tau_{\text{bit}}}{T_k}\right\rceil C_k$$
- Dù khung E-stop có ưu tiên cao nhất, nếu một khung BMS ưu tiên thấp hơn vừa kịp phát SOF trước đó 1 µs, CAN **không cắt ngang khung đang phát** → E-stop vẫn phải chờ trọn thời gian khung dài nhất đó ($B_m$).
- **Ví dụ thực tế:** Ở 500 kbit/s, có 4 khung 8 byte ($C = 270\text{ }\mu\text{s}$) chu kỳ 1; 2; 5; 10 ms ($U = 48{,}6\%$). Khung nhanh nhất (chu kỳ 1 ms) vẫn có thời gian đáp ứng xấu nhất lên tới **$270 + 270 = 540\text{ }\mu\text{s}$**!

---

## 9. Triển khai trên STM32: bxCAN (F4) vs FDCAN (G4/H7) và những chi tiết dễ "dính bẫy"

Khi chuyển từ dòng cũ STM32F4 (`bxCAN`) sang dòng mới STM32G4/H7 (`FDCAN`), có 3 điểm khác biệt sinh tử cần lưu ý:
1. **Global Filter mặc định của FDCAN:** `bxCAN` tự bỏ khung không khớp bộ lọc, nhưng **`FDCAN` mặc định lại NHẬN TẤT CẢ khung không khớp vào RX FIFO0**! Trên một bus đông đúc, RX FIFO chỉ có đúng 3 ngăn sẽ bị tràn ngay lập tức nếu bạn quên gọi `HAL_FDCAN_ConfigGlobalFilter(..., FDCAN_REJECT, ...)`.
2. **Tránh đảo ưu tiên TX:** Luôn chọn `FDCAN_TX_QUEUE_OPERATION` (phát theo ID nhỏ nhất) thay vì FIFO. Luôn kiểm tra mã trả về của `HAL_FDCAN_AddMessageToTxFifoQ` (báo lỗi khi cả 3 TX buffer đều đầy) và đếm số khung bị rơi.
3. **Thoát Bus Off có kiểm soát:** `bxCAN` có bit `ABOM` tự hồi phục, còn `FDCAN` tự set `CCCR.INIT = 1` và đứng chờ phần mềm xóa bit này. Đừng xóa ngay lập tức trong ngắt (sẽ gây spam nhiễu nếu dây đang chập) — hãy đặt cờ trong callback, đếm số lần và áp dụng thời gian giãn cách (**backoff**) trong task RTOS!
4. **Bộ lọc Mask hoạt động thế nào?** Khung được nhận khi `(ID & mask) == (filter_id & mask)`. Ví dụ `FilterID1 = 0x120`, `FilterID2 (mask) = 0x7F0` sẽ nhận trọn dải 16 ID từ `0x120` đến `0x12F` (ví dụ 16 khớp servo của 1 nhóm).
5. **Lưu ý phần cứng:** Board Nucleo chỉ có bộ điều khiển CAN trong chip, **chưa có chip Transceiver** — luôn phải nối thêm mạch transceiver và điện trở đầu cuối 120 Ω. Khi cần nghe lén bus đang chạy mà không ảnh hưởng gì (không gửi ACK), bật chế độ **Silent (Bus Monitoring)**.

---

## 10. Giao thức tầng trên: Khi 8 byte CAN thô là chưa đủ

CAN thô giống như dịch vụ chuyển phát chỉ nhận hộp nhỏ 8 byte. Để nạp firmware 256 kB hay điều khiển 8 trục servo của các hãng khác nhau, kỹ sư xây thêm tầng giao thức phía trên:

| Giao thức | Hệ sinh thái chính | Cơ chế hoạt động ngoài đời thực |
|---|---|---|
| **ISO-TP (ISO 15765-2)** | Ô tô, chẩn đoán, bootloader | Cắt gói dài (tới 4095 byte hoặc 32-bit length) thành **First Frame (`1L LL`)** + hàng loạt **Consecutive Frame (`2N`)**, điều tiết nhịp bằng **Flow Control (`3S BS STmin`)**. Nạp firmware 256 kB @ 500 kbit/s mất **~10 s** (Classical, 26 kB/s) nhưng chỉ còn **~1,7 s** với CAN FD 64 byte (500k/2M)! |
| **UDS (ISO 14229)** | Chẩn đoán & nạp lại ECU ô tô | Chạy trên ISO-TP. Dùng mã dịch vụ SID (`0x10` đổi phiên, `0x22/2E` đọc/ghi DID, `0x27` mở khóa seed/key, `0x34/36/37` tải firmware, `0x3E` giữ phiên). Thành công trả `SID + 0x40`; lỗi trả `7F SID NRC` (ví dụ `0x33` chưa mở khóa, `0x78` đang xử lý chờ tiếp). |
| **OBD-II (SAE J1979)** | Máy đọc lỗi gara ô tô (500 kbit/s) | Gửi hỏi chung tới `0x7DF`, ECU đáp ở `0x7E8`–`0x7EF`. Ví dụ Mode 01 PID `0x0C` cho vòng tua máy = $(256A + B)/4\text{ rpm}$; PID `0x0D` cho tốc độ = $A\text{ km/h}$. |
| **SAE J1939** | Xe tải, máy xúc, nông nghiệp (250/500 kbit/s) | Dùng ID **29 bit** chia thành Ưu tiên (3 bit) + PGN (PF/PS) + Địa chỉ nguồn (8 bit). Ví dụ `0x0CF00400` = ưu tiên 3, PGN `0xF004` (EEC1 tốc độ động cơ, độ phân giải 0,125 rpm/bit), nguồn `0x00`. Gói dài tới 1785 byte qua BAM/CMDT. |
| **CANopen (CiA 301 / 402)** | Robot công nghiệp, AGV, Servo | COB-ID 11 bit = `Mã chức năng (4 bit) + Node-ID (7 bit)`. Tách bạch **PDO** (thời gian thực không header) và **SDO** (cấu hình Từ điển đối tượng), quản lý trạng thái bằng **NMT/Heartbeat**, chuẩn hóa điều khiển động cơ bằng **CiA 402** (`0x6040` Controlword, `0x6041` Statusword, `0x60FF` vận tốc, `0x6064` vị trí). *(Xem sâu ở [19-canopen-truc-quan.md](19-canopen-truc-quan.md)).* |

---

## 11. File DBC và cái bẫy thứ tự byte (Intel vs Motorola)

Trên dây CAN chỉ có các byte hex vô hồn như `10 27 5A 03`. File **DBC (CAN Database)** là "cuốn từ điển dịch thuật" biến các bit thô đó thành con số vật lý có đơn vị (`rpm`, `degC`, `m/s`):
$$\text{Giá trị vật lý} = \text{raw} \times \text{factor} + \text{offset}$$

![Giải mã DBC Intel vs Motorola và Bảo vệ an toàn E2E](images/can-real-dbc-e2e.svg)

- **Cái bẫy kinh điển nhất khi giải mã tay:** Cùng hai byte `10 27` trên dây và hệ số `(0.25, 0)`:
  - Nếu là **Intel (`@1+`, little-endian)**: byte 0 là LSB → `0x2710` = 10 000 → **2500 rpm**.
  - Nếu đọc nhầm thành **Motorola (`@0+`, big-endian)**: `0x1027` = 4 135 → **1033,75 rpm**!
- Điểm cực kỳ nguy hiểm là con số `1033,75 rpm` vẫn **trông hoàn toàn hợp lý**, không báo lỗi, không crash — chỉ khiến bộ điều khiển AGV tính sai vận tốc ngầm! Cách phòng tránh tuyệt đối: **không bao giờ tự dịch bit bằng tay** cho DBC phức tạp, hãy dùng thư viện `cantools` và luôn kiểm chứng với một giá trị vật lý đã biết trước.

---

## 12. Công cụ và quy trình gỡ lỗi 7 bước từ dưới lên

Trên Linux (Ubuntu / Raspberry Pi / Jetson gắn trên AGV), bộ công cụ miễn phí **SocketCAN + `can-utils` + `python-can` + `cantools`** cực kỳ mạnh mẽ:
- Khởi tạo bus FD: `sudo ip link set can0 type can bitrate 500000 dbitrate 2000000 fd on` rồi `sudo ip link set can0 up`.
- Kiểm tra sức khỏe TEC/REC & trạng thái: `ip -details -statistics link show can0`.
- Bắt khung kèm thời gian: `candump -td -x can0`; đo tải bus trực tiếp: `canbusload can0@500000 -r`; ghi và phát lại tình huống lỗi: `candump -l can0` → `canplayer -I candump-*.log`.

### Quy trình gỡ lỗi "từ dưới lên" của kỹ sư thực chiến (đừng nhảy thẳng vào đọc code!)
1. **Ohm kế (tắt nguồn):** Đo `CAN_H` – `CAN_L` phải ra **≈ 60 Ω**.
2. **Vôn kế (bật nguồn, bus rảnh):** Cả hai dây phải ở **≈ 2,5 V** so với GND.
3. **Oscilloscope (đo vi sai):** Xung sạch, biên độ ~2 V, không vọt lố hay rung đuôi dài.
4. **Đo độ rộng bit ngắn nhất trên scope:** Xác nhận mọi nút đang chạy đúng bit rate và gần cùng điểm lấy mẫu.
5. **Đọc TEC / REC:** Phải gần 0 và đứng yên. (Nếu TEC dừng ở 128 → không có ACK; lỗi tăng khi bật động cơ → nhiễu đất chung; chạy 125 k được nhưng 1 M hỏng → nhánh rẽ dài/thiếu đầu cuối).
6. **Kiểm tra bộ lọc & FIFO:** Nếu `candump` thấy khung mà code MCU không thấy → kiểm tra lại Filter, ngắt, hoặc RX FIFO 3 phần tử bị tràn!
7. **Kiểm tra giải mã DBC:** Đối chiếu Intel/Motorola và factor/offset với phép đo thật.

---

## 13. An toàn chức năng (E2E) và bảo mật: CRC của CAN là chưa đủ!

Nhiều kỹ sư mới tin rằng *"CAN đã có CRC-15 mạnh lắm rồi nên dữ liệu chắc chắn an toàn"*. Thực tế trên AGV và ô tô thì **KHÔNG**:
- CRC-15 chỉ bảo vệ gói tin **trên đoạn dây đồng**. Nếu bộ điều khiển trung tâm bị treo cứng và lặp đi lặp lại mãi lệnh *"tiến tới 2 m/s"* cũ, CRC-15 vẫn đúng 100%, và xe sẽ đâm thẳng vào tường!
- **Giải pháp Bảo vệ đầu–cuối (AUTOSAR E2E)** (xem nửa phải hình `can-real-dbc-e2e.svg`):
  1. **Alive Counter (4 bit, `0..15`):** Tăng +1 sau mỗi khung; nếu bộ đếm đứng im hoặc nhảy cóc → nút phát đang treo hoặc mất gói.
  2. **Checksum (CRC-8, đa thức `0x1D`):** Tính trên toàn bộ payload **cộng thêm Data ID** → chống hỏng RAM và chống nhận nhầm ID.
  3. **Giám sát Timeout (2–5 chu kỳ):** Quá hạn không nhận được khung hợp lệ → ngắt lực động cơ về trạng thái an toàn ngay lập tức.
- **Bảo mật (CAN không có xác thực):** Bất kỳ ai cắm vào cổng OBD-II hay dây CAN của AGV đều có thể giả mạo ID `0x001` để điều khiển xe. Biện pháp phòng thủ theo chiều sâu: tách miền mạng qua **Gateway có lọc**, dùng **AUTOSAR SecOC** (gắn MAC rút gọn + bộ đếm độ tươi) hoặc **CANsec** trên CAN XL, và khóa chẩn đoán bằng seed/key chuẩn mật mã (không tự chế).

---

## 14. Những cái bẫy thực chiến hay gặp nhất

| Cái bẫy | Chuyện gì xảy ra trên thực tế? | Cách sửa đúng |
|---|---|---|
| Test 1 board không bật Loopback | Không có ACK, TEC dừng ở 128 và board gửi lặp khung đó mãi mãi. | Bật `FDCAN_MODE_EXTERNAL_LOOPBACK` hoặc nối thêm nút thứ 2. |
| Gắn đầu cuối ở mọi nút hoặc quên gắn | Sóng phản xạ méo bit, chạy tốc độ thấp được nhưng lên 500k–1M là lỗi. | Luôn đo **60 Ω** khi tắt nguồn ở 2 đầu xa nhất. |
| Dùng dao động RC nội (HSI) | Chạy thử trên bàn tốt, lắp vào AGV nóng máy là rớt mạng do lệch > 0,5%. | Bắt buộc dùng **thạch anh (HSE)** cho CAN. |
| Quên khóa Global Filter trên FDCAN | Mọi khung rác chui vào RX FIFO0 (chỉ 3 ngăn) làm tràn mất khung điều khiển. | Gọi `HAL_FDCAN_ConfigGlobalFilter(..., FDCAN_REJECT, ...)`. |
| Dùng TX FIFO cho khung khác ưu tiên | Khung chẩn đoán đẩy trước làm kẹt khung E-stop của chính MCU. | Dùng `FDCAN_TX_QUEUE_OPERATION` (phát theo ID). |
| Tính tải bus bằng 111 bit (bỏ qua nhồi bit) | Đến khi dữ liệu có nhiều bit giống nhau, khung phình lên 135 bit làm trễ hạn chót. | Luôn tính hạn chót với **135 bit** (Classical 8B). |
| Cắm nút Classical vào bus có CAN FD | Nút cũ thấy bit `FDF = 1` báo lỗi Form và phá sạch mọi khung FD. | Tách bus riêng hoặc dùng transceiver/controller FD-tolerant. |

---

## Tóm lại một câu cho mỗi chương

1. **Mô hình & kiến trúc:** CAN dùng một cặp dây xoắn đa master, nơi ID biểu thị *nội dung và độ ưu tiên* để mọi nút tự lọc phần cứng thay vì dùng địa chỉ đích.
2. **Lớp vật lý:** Cặp dây xoắn vi sai (`CAN_H − CAN_L`) tự triệt tiêu nhiễu đồng pha từ động cơ, và hai điện trở đầu cuối 120 Ω (đo tắt nguồn ≈ 60 Ω) là điều kiện sống còn chống phản xạ sóng.
3. **Phân xử không phá hủy:** Logic wired-AND giúp khung có ID nhỏ nhất (như E-stop) thắng tuyệt đối mà không mất 1 µs băng thông hay làm hỏng khung của ai.
4. **Cấu trúc khung:** Nhồi bit tạo cạnh đồng bộ và dành chuỗi 6 bit giống nhau cho cờ lỗi; ACK chỉ báo có nút nghe thấy trên dây, không thay thế xác nhận tầng ứng dụng.
5. **Bit timing & điểm lấy mẫu:** Mọi nút phải dùng thạch anh chính xác và chung điểm lấy mẫu (80% ô tô, 87,5% CANopen) để bù trễ dây và trôi đồng hồ.
6. **Phát hiện & cô lập lỗi:** Bộ đếm TEC/REC theo tỉ lệ +8/−1 buộc nút hỏng tự hạ cấp xuống Error Passive rồi rút hẳn vào Bus Off để cứu cả mạng.
7. **CAN FD:** Giữ tốc độ chậm lúc phân xử rồi tăng tốc 2–5 Mbit/s chở tới 64 byte ở pha dữ liệu, kết hợp TDC để bù trễ vòng transceiver ở tốc độ cao.
8. **Tải bus & thời gian đáp ứng:** Luôn tính tải theo nhồi bit xấu nhất (giữ < 50–70%), gộp lệnh hoặc chia bus khi nhiều khớp, và nhớ khung ưu tiên cao nhất vẫn phải đợi tối đa 1 khung đang phát dở.
9. **Triển khai STM32:** Trên FDCAN phải chủ động từ chối khung không khớp ở Global Filter, dùng TX Queue theo ID, và phục hồi Bus Off có giãn cách trong task.
10. **Giao thức tầng trên:** ISO-TP/UDS phục vụ chẩn đoán và nạp firmware; J1939 thống trị xe tải 29 bit; CANopen chuẩn hóa robot và servo công nghiệp.
11. **File DBC & thứ tự byte:** Một sai sót nhỏ giữa Intel (`@1+`) và Motorola (`@0+`) tạo ra con số sai nhưng "trông rất hợp lý" — luôn giải mã bằng `cantools` và kiểm chứng thực tế.
12. **Công cụ & gỡ lỗi:** Gỡ lỗi CAN luôn đi từ dưới lên: 60 Ω → 2,5 V tĩnh → dạng sóng vi sai → bit timing → TEC/REC → bộ lọc → giải mã DBC.
13. **An toàn chức năng & bảo mật:** CRC-15 không chống được ECU treo hay kẻ tấn công — luôn bọc thêm E2E (Alive Counter + CRC-8 + Timeout) và tách miền bảo mật.
14. **Lỗi hay gặp:** 90% sự cố CAN ngoài thực tế đến từ quên điện trở 60 Ω, dùng RC nội, tràn RX FIFO 3 ngăn, hoặc nhầm thứ tự byte DBC.
