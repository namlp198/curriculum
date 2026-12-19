# 19. CANopen — Hiểu sâu qua thế giới thực (Cánh tay Robot, Xe tự hành AGV & Mạng Servo CiA 402)

> **Tài liệu đồng hành cùng:** [19-canopen.md](../19-canopen.md) (bản tóm tắt kỹ thuật để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một cánh tay robot công nghiệp 8 trục** (hoặc xe AGV đa bánh) sử dụng **8 bộ điều khiển Servo của nhiều hãng khác nhau** (chuẩn CiA 402) nối chung một đường dây CAN 1 Mbit/s về một **Master PLC/MCU**. Nếu CAN thô chỉ là "đường cao tốc và quy tắc chạy xe", thì **CANopen** chính là toàn bộ "hệ thống biển báo, luật điều phối kho hàng, danh bạ thiết bị và quy trình khởi động an toàn" giúp cả 8 trục servo nói cùng một ngôn ngữ và chuyển động khớp pha từng mili-giây.

---

## 1. CANopen là gì? Vì sao nhà máy & Robot cần nó thay vì CAN thô?

CAN bus thuần túy (tầng 1 & 2) chỉ đảm bảo khung 8 byte đến nơi không lỗi, nhưng **không hề quy định** ID `0x185` mang ý nghĩa gì, byte nào là vận tốc, hay làm sao biết Servo số 5 vừa bị mất nguồn. Nếu tự chế giao thức trên CAN thô cho 2 MCU trên cùng một bo mạch thì rất gọn, nhưng khi lắp **8 bộ Servo từ 3 hãng khác nhau** lên một dây chuyền, tự quy ước sẽ trở thành ác mộng.

**CANopen (CiA 301)** lấp đầy toàn bộ khoảng trống đó với 5 mảnh ghép chuẩn hóa:
1. **Quy hoạch COB-ID sẵn có:** Nhìn ID biết ngay là lệnh sống còn, dữ liệu servo hay gói cấu hình.
2. **Từ điển Đối tượng (OD):** Mọi tham số của thiết bị đều nằm đúng "ngăn kéo" chuẩn hóa, đọc/ghi qua **SDO**.
3. **Đường cao tốc dữ liệu thời gian thực (PDO):** Cấu hình được nội dung, không tốn byte header.
4. **Quản lý vòng đời mạng (NMT, Heartbeat) & Báo lỗi khẩn (EMCY).**
5. **Tệp mô tả thiết bị (EDS/DCF):** Giúp cắm Servo hãng B thay cho Servo hãng A mà Master PLC vẫn hiểu ngay nhờ chuẩn hồ sơ thiết bị (**Device Profile**, như CiA 402 cho động cơ).

> **Khi nào KHÔNG nên dùng CANopen?** Khi bạn chỉ có 2 vi điều khiển trao đổi vài tín hiệu cố định trong một sản phẩm khép kín — chi phí RAM, bộ nhớ Flash cho stack, OD và công sức cấu hình sẽ là quá thừa.

---

## 2. COB-ID định sẵn: Bản đồ ưu tiên từ "sống còn" đến "nền"

Trong CANopen, mỗi khung CAN 11 bit gọi là một **COB-ID (Communication Object Identifier)**, được chia làm 2 phần rõ ràng:
- **4 bit cao (bit 10..7):** Mã chức năng (Function Code) — quyết định **mức độ ưu tiên** khi phân xử trên dây CAN!
- **7 bit thấp (bit 6..0):** **Node-ID** (từ `1` đến `127`; `0` dành cho quảng bá toàn mạng).

![Bản đồ ưu tiên COB-ID 11 bit trong CANopen](images/co-real-cobid-map.svg)

### Nhìn vào thiết kế thiên tài của bảng COB-ID
- **Tầng khẩn cấp (`0x000`, `0x080`, `0x080+ID`):** Lệnh quản trị mạng **NMT** (`0x000`) thắng mọi thứ; ngay sau đó là nhịp đồng bộ **SYNC** (`0x080`) và báo động cháy/quá dòng **EMCY** (`0x080 + ID`).
- **Tầng điều khiển thời gian thực (`0x180`–`0x57F`):** Toàn bộ **TPDO1–4** và **RPDO1–4** nằm ở đây. Nhớ góc nhìn của **thiết bị (node)**: **TPDO** là cái Servo *phát ra* (Transmit — ví dụ vị trí encoder), còn **RPDO** là cái Servo *nhận vào* (Receive — ví dụ vận tốc đặt từ Master).
- **Tầng cấu hình & giám sát (`0x580`–`0x7E5`):** **SDO** (`0x580+ID`, `0x600+ID`) và **Heartbeat** (`0x700+ID`) cố tình được xếp ID lớn nhất (ưu tiên thấp nhất). Hệ quả tuyệt vời ngoài đời thực: dù kỹ sư đang dùng SDO tải cấu hình nặng hay đọc log lỗi, **SDO tự động nhường đường hoàn toàn cho PDO**, không bao giờ làm giật khung điều khiển Servo!
- **Tính nhanh COB-ID:** TPDO2 của Node `0x25` = `0x280 + 0x25 = 0x2A5`. Heartbeat của Node `5` = `0x700 + 5 = 0x705`.
- **Cấm kỵ tuyệt đối:** Hai nút có cùng Node-ID sẽ cùng phát một COB-ID (ví dụ cùng phát Heartbeat `0x705`) → đâm nhau ở vùng dữ liệu gây lỗi Bit/CRC hàng loạt!

---

## 3. Từ điển Đối tượng (OD) & Tệp EDS/DCF: "Tủ hồ sơ" của mọi thiết bị

Mọi thứ một bộ Servo cho thế giới bên ngoài nhìn thấy — từ số serial, chu kỳ heartbeat cho đến vị trí encoder và lệnh quay động cơ — đều được đặt trong một "tủ hồ sơ" gọi là **Object Dictionary (OD)**. Mỗi ô nhớ có địa chỉ gồm **Index 16 bit** (tên ngăn kéo) và **Subindex 8 bit** (số thư mục bên trong), đi kèm kiểu dữ liệu và quyền truy cập (`ro`, `wo`, `rw`, `const`).

![Từ điển Đối tượng OD của Servo Node 5 và Luồng EDS/DCF](images/co-real-od-cabinet.svg)

### Ba khu vực chuẩn hóa của tủ hồ sơ OD
1. **`0x1000`–`0x1FFF` (Truyền thông CiA 301):** Giống nhau ở mọi thiết bị CANopen.
   - `0x1000` (Device type — ví dụ báo mình là Servo CiA 402), `0x1018` (Identity: Vendor, Product, Revision, Serial — dùng để xác minh đúng phần cứng trước khi nạp firmware).
   - `0x1001` (Error register) và `0x1003` (Lịch sử lỗi).
   - `0x1016` / `0x1017` (Heartbeat consumer / producer tính bằng ms; `0` = tắt).
   - `0x1010` / `0x1011`: Ghi chữ `"save"` (`0x65766173`) để lưu cấu hình vào Flash, hoặc `"load"` (`0x64616F6C`) để khôi phục mặc định (cơ chế chữ ký 4 byte chống ghi nhầm!).
   - `0x1400+` / `0x1600+` (cấu hình & ánh xạ RPDO), `0x1800+` / `0x1A00+` (TPDO), và `0x1F50`–`0x1F57` (nạp chương trình CiA 302-3).
2. **`0x2000`–`0x5FFF` (Riêng nhà sản xuất):** Hãng tự định nghĩa các thông số đặc thù (hệ số PID nội bộ, nhiệt độ MOSFET...).
3. **`0x6000`–`0x9FFF` (Device Profile — CiA 401 I/O, CiA 402 Servo):** Ngôn ngữ chung giúp đổi Servo hãng khác mà không phải viết lại phần mềm Master!

### EDS vs DCF — Quy tắc "Một nguồn chân lý"
- **EDS (Electronic Data Sheet):** Tệp INI mô tả cấu trúc OD của một *dòng sản phẩm* (ví dụ Servo Model X).
- **DCF (Device Configuration File):** Là bản EDS đã điền sẵn giá trị cụ thể (Node-ID = 5, Heartbeat = 500 ms) cho một nút trong dự án.
- **Kinh nghiệm xương máu:** Luôn dùng công cụ (như `CANopenEditor`) sinh đồng thời **mã C cho firmware** và **tệp EDS cho Master** từ cùng một tệp gốc. Nếu sửa tay lệch nhau, Master sẽ ghi nhầm địa chỉ mà không hề báo lỗi!

---

## 4. NMT, Boot-up và Heartbeat: Nhạc trưởng giữ an toàn cho cả dây chuyền

![Trạng thái NMT](../images/canopen-nmt.svg)

Một bộ Servo khi vừa đóng điện không được phép quay động cơ ngay lập tức (nhỡ thông số PDO chưa được cấu hình xong!). **NMT (Network Management)** ép mọi nút phải đi qua một vòng đời chặt chẽ:
1. **Initialisation:** Nút tự khởi tạo phần cứng, phát duy nhất 1 khung **Boot-up** (`0x700 + ID`, payload 1 byte `0x00`) rồi tự chuyển sang **Pre-operational**.
2. **Pre-operational (Chế độ cấu hình):** **SDO chạy được**, nhưng **PDO bị khóa im lặng**. Master tranh thủ lúc này đọc `0x1000`/`0x1018` kiểm tra thiết bị, cấu hình PDO mapping và đặt Heartbeat.
3. **Operational (Chế độ chạy thật):** Master phát khung NMT Start (`000# 01 05` cho Node 5, hoặc `000# 01 00` quảng bá cho cả 8 trục) → **PDO chính thức mở van chạy**! (SDO vẫn hoạt động ở nền).
4. **Stopped:** Khi cần cô lập một trục, Master gửi `000# 02 05` → khóa cả PDO lẫn SDO, chỉ giữ lại NMT và Heartbeat.

### Heartbeat — "Nhịp tim" bắt đứt dây trong vài trăm mili-giây
- Mỗi nút định kỳ phát khung `0x700 + ID` gồm đúng 1 byte báo trạng thái: `0x04` (Stopped), `0x05` (Operational), `0x7F` (Pre-operational).
- Bên giám sát (Consumer) cài timeout ở `0x1016`. Nếu quá hạn không thấy "nhịp tim" của Servo bánh trái (do đứt cáp hoặc mất nguồn), Master lập tức nhận diện lỗi (EMCY `0x8130`) và **chuyển cả xe AGV sang trạng thái dừng an toàn** (không để bánh phải vẫn quay kéo xe đâm vào kệ hàng!).
- *(Lưu ý: Không dùng cơ chế cũ Node Guarding dùng khung RTR cho thiết kế mới).*

---

## 5. SDO: Đọc/ghi từ điển OD — Từ 4 byte gọn nhẹ tới nạp Firmware 64 KiB

**SDO (Service Data Object)** là kênh hỏi–đáp 1-1 giữa **Client (Master, gửi ở `0x600 + ID`)** và **Server (Thiết bị, đáp ở `0x580 + ID`)**. Byte 0 là mã lệnh, byte 1–2 là Index (little-endian), byte 3 là Subindex, byte 4–7 là dữ liệu.

![So sánh SDO và PDO trên Servo Node 5](images/co-real-sdo-vs-pdo.svg)

### Ba chế độ truyền SDO ngoài đời thực
1. **Expedited (≤ 4 byte — chỉ tốn 2 khung):** Dùng cho 95% việc cấu hình tham số.
   - *Đọc Vendor-ID (`0x1018:01`) của Node 5:* Master gửi `0x605: 40 18 10 01 00 00 00 00` → Servo đáp `0x585: 43 18 10 01 <4 byte>`.
   - *Đặt Heartbeat = 500 ms (`0x01F4`, little-endian là `F4 01`) vào `0x1017:00`:* Master gửi `0x605: 2B 17 10 00 F4 01 00 00` (`2B` = ghi 2 byte) → Servo đáp `0x585: 60 17 10 00 00 00 00 00`.
2. **Segmented (> 4 byte — chuỗi dài, tên thiết bị):** Khởi đầu bằng `21` (ghi) hoặc `41` (đọc), sau đó cắt từng mảnh **7 byte**, đảo **toggle bit** sau mỗi mảnh và chờ xác nhận từng mảnh một → hiệu dụng ở 500 kbit/s đạt **≈ 15,8 kB/s**.
3. **SDO Block (dữ liệu lớn, nạp Firmware):** Gửi một lèo cả khối `blksize` (1–127) mảnh liên tiếp rồi mới chờ **1 khung ACK duy nhất** → tốc độ tăng gấp đôi lên **≈ 31,3 kB/s** ở 500 kbit/s!

![SDO block download](../images/canopen-sdo-block.svg)

### Chi tiết kỹ thuật cực hay của SDO Block & Bài toán chọn `blksize`
- Khởi đầu `C6` (có CRC-16 XMODEM poly `0x1021`, `crc("123456789") = 0x31C3`); server đáp `A4` kèm `blksize` mà RAM của nó chứa nổi (`RAM = blksize × 7` byte).
- **Nghịch lý chọn `blksize` khi môi trường có nhiễu:** Nếu chọn `blksize = 127` trên đường dây sạch, 64 KiB chỉ mất **2,1 s**. Nhưng nếu dây gần động cơ bị rơi **5% gói**, mỗi lần rớt 1 đoạn là phải truyền lại toàn bộ phần đuôi của block → `blksize = 127` phình lên tới **14,0 s**, trong khi chọn **`blksize = 16`** chỉ mất **3,3 s** (và `blksize = 32` mất 4,6 s)!
- **Kỷ luật của Server:** Khi có lỗi (sai kiểu `0x06070010`, ghi vào ô RO `0x06010002`, sai trạng thái `0x08000022`, quá chiều dài PDO `0x06040042`...), Server **phải luôn trả khung Abort (`0x80`) kèm đúng mã**, tuyệt đối không im lặng để Client treo chờ timeout.

---

## 6. PDO & Tải bus: Đường cao tốc thời gian thực cho cánh tay Robot

Nếu SDO giống như gửi thư bảo đảm có biên nhận thì **PDO (Process Data Object)** là băng chuyền siêu tốc: **1–8 byte dữ liệu thuần, 0 byte header, 0 ACK ứng dụng**. Cả bên gửi lẫn bên nhận đều đã thống nhất trước *"2 byte đầu là Statusword, 4 byte sau là Vị trí Encoder"* thông qua bảng **Mapping**.

### Cấu hình Mapping & 5 bước đổi Mapping an toàn
- Mỗi mục trong bảng Mapping (`0x1600+n` cho RPDO, `0x1A00+n` cho TPDO) là một số 32 bit: `(index << 16) | (subindex << 8) | độ dài bit`. Ví dụ `0x60410010` = Statusword `0x6041:00`, dài `0x10` (16 bit).
- **Trình tự 5 bước bất di bất dịch (ở Pre-operational):** (1) Đặt bit 31 của COB-ID = `1` để **tắt PDO** → (2) Ghi mapping subindex `0` = `0` → (3) Ghi các mục mới → (4) Ghi subindex `0` = số mục → (5) Xóa bit 31 = `0` để **bật lại PDO**. Nếu cố sửa khi PDO đang bật, khung gửi ra sẽ bị trộn nửa cũ nửa mới cực kỳ nguy hiểm!

### Khi nào TPDO được phát ra? (Transmission Type)
- **`0` (Acyclic synchronous):** Chỉ phát ở cạnh SYNC kế tiếp nếu dữ liệu vừa thay đổi.
- **`1`–`240` (Cyclic synchronous):** Cứ mỗi `N` nhịp SYNC thì phát 1 lần (ví dụ `N = 1` là phát ở mọi chu kỳ SYNC — chuẩn mực cho điều khiển cánh tay robot!).
- **`254` / `255` (Event-driven):** Phát ngay khi giá trị thay đổi (có thể giới hạn bằng **Inhibit time** bội 100 µs để chống spam bus) hoặc khi hết **Event timer** (ms).

### Tính tải bus cho cánh tay Robot 8 trục — Đừng đoán mò!
Công thức với 1 SYNC (47 bit) + $N$ nút × (1 RPDO + 1 TPDO, mỗi khung 8 byte danh định 111 bit):
$$\text{Tổng bit/chu kỳ} = 47 + 2 \cdot N \cdot 111, \qquad \text{Tải bus} = \frac{\text{Tổng bit}}{\text{Tốc độ} \times \text{Chu kỳ}}$$

![Tải bus theo chu kỳ SYNC](../images/canopen-busload.svg)

![Đồng bộ chuyển động 8 trục Servo bằng SYNC và Giới hạn chu kỳ](images/co-real-sync-motion.svg)

Nhìn con số thực tế cho **8 trục Servo (PDO 8 byte hai chiều = 1823 bit/chu kỳ)**:
- **SYNC 1 ms (1 kHz) ở 1 Mbit/s:** Tải = **182%** → **VỠ BUS (không khả thi!)** (ở 500 kbit/s là 365%).
- **SYNC 2 ms (500 Hz) ở 1 Mbit/s:** Tải = **91%** → quá căng, không còn chỗ cho nhồi bit xấu nhất (135 bit) hay SDO/EMCY.
- **SYNC 5 ms (200 Hz) ở 1 Mbit/s:** Tải = **36,5%** → **KHỎE**, đạt chuẩn thiết kế `< 50%`!
- *(Trong khi đó, Heartbeat 100 ms của cả 8 nút chỉ tốn $8 \times 55 / 0{,}1 = 4{,}4\text{ kbit/s}$, tức vỏn vẹn **0,44%** ở 1 Mbit/s).*
- **Thứ tự chữa khi quá tải:** Giảm kích thước payload (chỉ map đúng byte cần) → chia thành 2 bus → tăng chu kỳ SYNC → chuyển tín hiệu chậm sang gửi theo sự kiện → lên CAN FD.

---

## 7. SYNC, EMCY và TIME: Đồng bộ pha và Báo động tức thì

- **SYNC (`0x080`, 0 byte):** Giống tiếng hô *"1, 2, 3 — BẮT ĐẦU!"* của nhạc trưởng (chu kỳ đặt ở `0x1006` tính bằng µs). Tại đúng cạnh SYNC, cả 8 trục Servo **đồng thời chốt** lệnh RPDO đã nhận sẵn và **đồng thời chụp** giá trị Encoder để gửi về TPDO. Nhờ đó cánh tay robot vẽ đường tròn mượt mà, không bị trục đi trước trục đi sau.
- **EMCY (`0x080 + ID`, 8 byte):** Ngay khi Servo bị kẹt cơ khí gây quá dòng hay quá nhiệt MOSFET, nó bắn khung EMCY gồm `[2 byte mã lỗi LE | 1 byte Error Register | 5 byte riêng hãng]`. Vì COB-ID là `0x080 + ID` (ưu tiên cao hơn tất cả PDO!), Master nhận được tin báo cháy trong vòng vài trăm micro-giây:
  - `0x2000` / `0x3000`: Lỗi dòng / áp; `0x4000`: Quá nhiệt; `0x5000`/`0x6000`: Phần cứng/phần mềm.
  - `0x8110`: Tràn bộ nhận CAN; `0x8120`: Error Passive; `0x8130`: Mất Heartbeat; `0x8140`: Phục hồi sau Bus Off.
  - Khi hết lỗi, nút phát EMCY mã **`0x0000`**.
- **TIME (`0x100`):** Khung đồng bộ đồng hồ thời gian thực (timestamp) cho toàn mạng.

---

## 8. Node-ID và LSS: Lắp 50 bộ Servo giống hệt nhau mà không cần gạt công tắc

Truyền thống, kỹ sư phải gạt dãy công tắc **DIP switch** trên từng bo Servo để đặt Node-ID `1, 2, ..., 8`. Nhưng khi bảo trì một trục nằm sâu trong khớp cánh tay robot kín mít (chống nước IP67), việc tháo vỏ gạt DIP switch là cực hình.

**LSS (Layer Setting Services — CiA 305)** giải quyết bằng phần mềm:
- Servo mới xuất xưởng chưa có địa chỉ sẽ mang Node-ID tạm **`255`** (chưa cấu hình) và lắng nghe ở `0x7E5` (đáp `0x7E4`).
- Master dùng bộ bốn định danh duy nhất ở `0x1018` (Vendor, Product, Revision, Serial) — hoặc thuật toán tìm nhị phân **LSS Fast Scan** khi chưa biết Serial — để gọi đích danh từng bo và cấp Node-ID mới rồi lưu vào Flash!

---

## 9. Device Profile CiA 402: Điều khiển mọi hãng Servo bằng một bộ lệnh duy nhất

**CiA 402** là lý do CANopen thống trị ngành robot và tự động hóa. Dù bạn dùng Servo của hãng Đức, Nhật hay tự làm trên STM32, các đối tượng cốt lõi đều giống nhau:
- `0x6040` **Controlword** (lệnh điều khiển máy trạng thái), `0x6041` **Statusword** (trạng thái thực).
- `0x6060` **Modes of Operation:** `1` (Profile Position), `3` (Profile Velocity), `6` (Homing), `8` (CSP — Vị trí đồng bộ chu kỳ), `9` (CSV — Vận tốc đồng bộ), `10` (CST — Mô-men đồng bộ).
- `0x60FF` (Vận tốc đặt), `0x6064` (Vị trí thực từ Encoder).

![Máy trạng thái Servo CiA 402 — Khởi động an toàn](images/co-real-cia402-fsm.svg)

### Quy trình khởi động 3 bước bắt buộc: `0x06 → 0x07 → 0x0F`
Để ngăn động cơ bất ngờ giật mạnh khi vừa cấp điện, CiA 402 bắt buộc Master phải đi từng nấc và **kiểm tra `statusword & 0x6F` khớp từng bước** trước khi gửi bước kế tiếp:
1. Gửi **`0x06`** (Shutdown) → chờ `status & 0x6F == 0x21` (*Ready to switch on*).
2. Gửi **`0x07`** (Switch on) → chờ `0x23` (*Switched on* — đóng rơ-le cấp nguồn DC bus).
3. Gửi **`0x0F`** (Enable operation) → chờ `0x27` (*Operation enabled* — động cơ giữ lực và sẵn sàng quay!).
- Muốn ngắt lực ngay lập tức: gửi **`0x00`** (Disable voltage → về `0x40`).
- Khi gặp sự cố nhảy sang **Fault**: chỉ thoát được bằng **cạnh lên `0x80`** (Fault reset — tức gửi `0x00` rồi `0x80`).

> **Nguyên tắc an toàn sinh tử:** Dừng khẩn cấp (E-stop) bảo vệ con người **tuyệt đối không được dựa vào PDO thường** — phải dùng mạch ngắt mô-men phần cứng độc lập (**STO — Safe Torque Off**) hoặc chuẩn **CANopen Safety (CiA 304)**.

---

## 10. Cập nhật Firmware qua CANopen (CiA 302-3): Nạp hàng chục nút không cần tháo vỏ

Trên cánh tay robot hay nhà kho có 16 bo mạch kín mít, bạn không thể cầm mạch nạp ST-Link đi cắm từng bo. **CiA 302-3** chuẩn hóa việc nạp firmware ngay trên dây CAN bằng 4 đối tượng (`0x1F50`–`0x1F57`):

![Nạp Firmware qua CANopen CiA 302-3 và chọn blksize khi có nhiễu](images/co-real-fw-update.svg)

1. **Xác minh danh tính (`0x1018`):** Chắc chắn đang nạp đúng bo Servo khớp 5, không nạp nhầm firmware BMS sang Servo!
2. **Vào Bootloader (`0x1F51:1 = 0`):** Dừng ứng dụng đang chạy, nhảy về Bootloader và phát khung Boot-up báo sẵn sàng.
3. **Xóa Flash (`0x1F51:1 = 3`):** Thao tác xóa sector Flash có thể mất **vài giây** → Master bắt buộc phải **nới rộng SDO timeout** riêng cho lệnh này!
4. **Đẩy ảnh Firmware qua SDO Block (`0x1F50:1`):** Bootloader gom đủ từng block (có CRC-16 XMODEM), ghi xong xuống Flash rồi mới trả ACK cho block đó.
5. **Kiểm tra (`0x1F56`, `0x1F57`) & Xác thực chữ ký:** Kiểm tra bit trạng thái flash, đối chiếu CRC32, version và **chữ ký số** (vì SDO truyền rõ trên dây, không mã hóa/xác thực!).
6. **Khởi chạy (`0x1F51:1 = 1`):** Nhảy vào firmware mới.

- **Con số thực tế ở 500 kbit/s (chưa tính thời gian xóa/ghi Flash):** Nạp 64 KiB mất **4,16 s** (Segmented) nhưng chỉ còn **2,10 s** với **SDO Block**. Cập nhật tuần tự 16 nút × 128 KiB tốn khoảng **67 giây**.

---

## 11. Công cụ thực chiến cho kỹ sư CANopen

- **Soạn OD & sinh mã tự động:** `CANopenEditor` (tạo tệp `.xdd` / `.eds` và sinh thẳng mã C cho OD).
- **Stack nhúng trên MCU:** `CANopenNode` (mã nguồn mở C rất mạnh, có sẵn cổng cho STM32 / Zephyr).
- **Master & tự động hóa kiểm thử trên PC:** Thư viện `python-canopen` (`node.sdo[0x1017].raw = 500`, `node.nmt.state = "OPERATIONAL"`, `node.sdo.open(0x1F50, 1, "wb", size=n, block_transfer=True)`). Đặc biệt có thể chạy thử toàn bộ logic trên bus `virtual` của `python-can` mà **chưa cần phần cứng thật**!
- **Bắt khung & đo đạc:** `candump`/`cansend` (SocketCAN), CAN Analyzer giải mã CANopen, oscilloscope vi sai và Ohm kế 60 Ω.

---

## 12. Những cái bẫy thực chiến hay gặp nhất

| Cái bẫy | Chuyện gì xảy ra trên Robot/AGV? | Cách sửa đúng |
|---|---|---|
| Hai nút trùng Node-ID | Lỗi Bit/CRC nổ hàng loạt trên bus ngay khi bật nguồn. | Kiểm tra DIP switch / LSS và soi trên Analyzer. |
| Sửa tay EDS lệch với OD firmware | Master ghi nhầm tham số mà không báo lỗi gì. | Sinh cả mã C lẫn EDS từ **một tệp gốc duy nhất**. |
| Đổi mapping PDO khi chưa tắt bit 31 | Khung PDO gửi ra bị trộn dữ liệu nửa cũ nửa mới. | Luôn đi đủ 5 bước (tắt bit 31 → xóa → ghi → bật lại). |
| Không tính tải bus trước khi chọn chu kỳ | 8 trục Servo 1 kHz (PDO 8B hai chiều) ngốn **182%** ở 1 Mbit/s → mất gói liên tục. | Giữ tải < 50% (tính cả nhồi bit xấu nhất); tăng chu kỳ hoặc chia bus. |
| Để SDO timeout ngắn cho lệnh xóa Flash | Lệnh `0x1F51:1 = 3` mất 2–3 giây khiến Master tưởng chết và hủy nạp giữa chừng. | Đặt timeout riêng đủ lớn cho lệnh xóa Flash. |
| Xử lý SDO trong ngắt (ISR) / khóa OD khi ghi Flash | Chặn CPU quá lâu làm rớt khung PDO và mất Heartbeat. | ISR chỉ nhận khung vào hàng đợi; xử lý SDO ở task nền. |
| Quên gửi NMT Start | Nút nằm mãi ở Pre-operational, cấu hình đúng hết nhưng PDO im thin thít! | Sau khi cấu hình SDO xong, luôn gửi `000# 01 <ID>`. |
| Không xử lý sự kiện mất Heartbeat | Đứt dây cáp nhưng Servo vẫn giữ vận tốc cuối cùng và lao đi mãi! | Bắt buộc định nghĩa hành động dừng an toàn và **test bằng cách rút cáp thật**. |
| Ghi `0x1F50` khi ứng dụng đang chạy | Nút từ chối với mã Abort `0x08000022` (sai trạng thái thiết bị). | Phải gửi `0x1F51:1 = 0` về Bootloader trước. |
| Coi CANopen là an toàn bảo mật | Ai cắm vào bus cũng gửi được NMT Stop hoặc nạp firmware giả. | Tách bus, kiểm soát truy cập vật lý, và **ký số ảnh firmware**. |

---

## Tóm lại một câu cho mỗi chương

1. **CANopen là gì:** CANopen biến mạng CAN thô thành hệ sinh thái chuẩn hóa (OD, SDO, PDO, NMT, EDS) để nhiều thiết bị từ nhiều hãng cắm vào là chạy chung được.
2. **COB-ID định sẵn:** Cấu trúc 4 bit chức năng + 7 bit Node-ID đảm bảo lệnh sống còn (NMT/SYNC/EMCY) và điều khiển (PDO) luôn thắng cấu hình (SDO) khi phân xử.
3. **Từ điển đối tượng (OD):** Mọi tham số thiết bị nằm trong tủ hồ sơ `[Index:Subindex]` chuẩn hóa, và luôn phải sinh mã firmware + tệp EDS từ một nguồn duy nhất.
4. **NMT, boot-up & heartbeat:** Nút khởi động vào Pre-operational để cấu hình SDO, chỉ mở PDO khi nhận NMT Start, và dùng Heartbeat để phát hiện đứt dây kịp thời.
5. **SDO:** Kênh hỏi–đáp đọc/ghi OD có kiểm tra lỗi và mã Abort, với SDO Block (~31,3 kB/s) giúp nạp firmware nhanh gấp đôi nhưng cần chọn `blksize` vừa phải (16–32) khi bus có nhiễu.
6. **PDO & tải bus:** PDO chở 100% dữ liệu thời gian thực không header (đổi mapping phải tắt bit 31 trước), và luôn phải tính tải bus dưới 50% trước khi chốt chu kỳ SYNC.
7. **SYNC, EMCY & TIME:** SYNC (`0x080`) ép mọi trục servo chốt lệnh và lấy mẫu encoder cùng một khoảnh khắc; EMCY (`0x080+ID`) báo động sự cố phần cứng tức thì với ưu tiên cao hơn PDO.
8. **Node-ID & LSS:** LSS (CiA 305) cho phép Master gán địa chỉ Node-ID qua phần mềm dựa trên `0x1018` hoặc Fast Scan mà không cần tháo vỏ gạt DIP switch.
9. **Device profile CiA 402:** Chuẩn hóa mọi hãng Servo về cùng máy trạng thái khởi động `0x06 → 0x07 → 0x0F` (chờ statusword khớp từng bước), và E-stop luôn phải độc lập với PDO thường.
10. **Cập nhật firmware (CiA 302-3):** Đi qua trình tự kiểm tra `0x1018` → về Bootloader → xóa Flash (timeout dài) → đẩy SDO Block vào `0x1F50` → xác thực chữ ký → khởi chạy.
11. **Công cụ:** Bộ ba `CANopenEditor` + `CANopenNode` + `python-canopen` (kèm bus `virtual`) cho phép phát triển và kiểm thử trọn vẹn ngay cả trước khi có mạch thật.
12. **Lỗi hay gặp:** Đa số lỗi CANopen thực tế đến từ quên NMT Start, lệch EDS với firmware, không tính tải bus 8 trục, quên tăng timeout xóa Flash, và quên test rút cáp Heartbeat.
