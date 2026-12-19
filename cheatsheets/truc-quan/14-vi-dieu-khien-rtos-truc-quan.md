# 14. Vi điều khiển, ngoại vi và RTOS — Hiểu sâu qua thế giới thực (Bo điều khiển Robot tự hành & Hệ thống nhúng RTOS)

> **Tài liệu đồng hành cùng:** [14-vi-dieu-khien-rtos.md](../14-vi-dieu-khien-rtos.md) (bản tóm tắt công thức và thanh ghi để tra cứu nhanh).
>
> **Cách đọc hiệu quả:** Hãy tưởng tượng xuyên suốt tài liệu này có **một bo mạch điều khiển thời gian thực của robot tự hành** dùng vi điều khiển **STM32F4 (ARM Cortex-M4F, 180 MHz)** chạy **FreeRTOS**. Bo mạch này đồng thời lái hai động cơ bánh xe BLDC bằng cầu H 24 V, đọc encoder 1000 PPR, lấy mẫu IMU 6 trục ở 1 kHz qua SPI, đọc pin BMS qua I²C, giao tiếp với máy tính ROS 2 qua CAN 500 kbit/s và UART/RS-485. Mọi thanh ghi, con số µs, kHz và cơ chế RTOS dưới đây đều là thứ giúp robot chạy mượt mà không bao giờ cháy mạch hay treo giữa nhà kho.

---

## 1. Timer, PWM và encoder: Đôi tay lái động cơ và đôi mắt đếm vòng bánh xe

$$
f_{\text{update}} = \frac{f_{\text{timer}}}{(\mathrm{PSC} + 1)(\mathrm{ARR} + 1)}, \qquad \text{duty} = \frac{\mathrm{CCR}}{\mathrm{ARR} + 1}, \qquad \text{độ phân giải} = \log_2(\mathrm{ARR} + 1)\ \text{bit}
$$

![Bộ đếm, ngưỡng CCR và xung PWM](../images/mc-pwm.svg)

### 1.1. Bản chất của PSC, ARR và CCR khi lái động cơ bánh xe 20 kHz
Vi điều khiển không xuất ra điện áp tương tự mượt mà 12 V để chạy nửa tốc độ động cơ 24 V; thay vào đó, nó bật tắt MOSFET cực nhanh (PWM) ở **20 kHz** — vừa vượt ngưỡng tai người (động cơ không kêu rít khó chịu), vừa đủ nhanh so với hằng số thời gian cuộn dây.
- **PSC (Prescaler):** Bộ chia xung nhịp đầu vào.
- **ARR (Auto-Reload Register):** Đỉnh đếm quyết định chu kỳ PWM.
- **CCR (Capture/Compare Register):** Ngưỡng so sánh quyết định độ rộng xung (`CNT < CCR` thì xuất mức cao).
- **Ví dụ số trên STM32F4:** Timer chạy ở $f_{\text{timer}} = 90\text{ MHz}$, cần $f_{\text{PWM}} = 20\text{ kHz}$:
  $$(\mathrm{PSC} + 1)(\mathrm{ARR} + 1) = \frac{90\,000\,000}{20\,000} = 4500$$
  - Vì sao luôn chọn **PSC nhỏ nhất** sao cho $\mathrm{ARR} \le 65\,535$ (với timer 16 bit)? Nếu bạn chọn $\mathrm{PSC} = 0, \mathrm{ARR} = 4499$, bạn có tới **4500 nấc điều chỉnh tốc độ** ($\log_2(4500) \approx 12{,}1\text{ bit}$), động cơ tăng tốc êm ru. Ngược lại, nếu chia $\mathrm{PSC} = 89$ để $\mathrm{ARR} = 49$, bạn chỉ còn 50 nấc thô kệch (~5,6 bit), xe sẽ giật cục ở tốc độ thấp!
- **Đếm lên (căn cạnh) vs Đếm lên–xuống (căn giữa):** Khi lái động cơ BLDC/FOC, ta dùng chế độ **căn giữa** (đếm từ 0 lên ARR rồi lùi về 0) để xung 3 pha đối xứng quanh giữa chu kỳ, giúp giảm gợn dòng và cho phép ADC lấy mẫu dòng điện chính xác ngay giữa lúc không có chuyển mạch (tần số PWM giảm một nửa cho cùng ARR).

### 1.2. Dead-Time, Preload và Encoder x4: Sống còn trên cầu H thật

![Điều khiển động cơ Robot: Cầu H Dead-Time và Encoder x4](images/mc-real-pwm-deadtime.svg)

- **Dead-time (Thời gian chết) — Tại sao thiếu nó là cháy MOSFET ngay lập tức?**
  - Trên nửa cầu H (nửa trái hình trên), MOSFET trên Q1 nối với `+24 V` và MOSFET dưới Q2 nối với `GND`. Do điện dung cực cổng, MOSFET mất vài chục đến vài trăm nano-giây mới tắt hẳn.
  - Nếu lệnh bật Q2 xuất ra ngay thời điểm tắt Q1, cả hai khóa sẽ **cùng dẫn trong tích tắc** (hiện tượng *shoot-through*), nối thẳng nguồn pin 24 V xuống đất tạo dòng ngắn mạch hàng trăm Ampe!
  - Timer nâng cao (TIM1/TIM8 trên STM32) tự động chèn **dead-time** (ví dụ $500\text{ ns}$) ép cả Q1 và Q2 cùng tắt trước khi khóa kia bật.
- **Preload (`ARPE`, `OCxPE`) — Tránh gai dòng đột ngột:**
  - Nếu vòng PID cập nhật `CCR` mới giữa lúc bộ đếm `CNT` đang chạy mà **tắt preload**, `CNT` có thể vừa vượt qua giá trị `CCR` mới → xung bị kẹt ở mức cao suốt cả chu kỳ (100% duty!), gây một cú giật dòng mạnh trên bánh xe.
  - Bật preload giúp `CCR` mới nằm chờ ở thanh ghi đệm (*shadow register*) và chỉ có hiệu lực sạch sẽ tại **Update Event** kế tiếp.
- **Encoder chế độ x4 và bài toán đo tốc độ chậm:**
  - Nửa phải hình trên cho thấy 2 kênh A và B lệch pha 90°. Bộ đếm phần cứng của timer bắt cả cạnh lên lẫn cạnh xuống của cả hai kênh, nhân độ phân giải lên **$4 \times \mathrm{PPR}$** (encoder 1000 PPR thành 4000 xung/vòng) và tự biết chiều quay thuận/nghịch.
  - **Ví dụ số:** Đọc mỗi $\Delta t = 1\text{ ms}$ thấy $\Delta\mathrm{CNT} = 200$:
    $$v = \frac{200}{4000} \times \frac{60}{0{,}001} = 3000\text{ vòng/phút}$$
    Nhưng mỗi 1 xung sai lệch đã tương đương **15 vòng/phút**! Khi robot bò chậm (ví dụ 30 vòng/phút), trong 1 ms chỉ có 2 xung — sai số lượng tử hóa lên tới 50%!
  - **Giải pháp thực chiến khi tốc độ chậm:** Thay vì đếm số xung trong cửa sổ thời gian cố định, chuyển sang **đo chu kỳ giữa 2 xung liên tiếp** bằng **Input Capture** (dùng xung nhịp 90 MHz để bấm giờ chính xác từng 11 ns).

---

## 2. Ngắt (Interrupt) và DMA: Giải phóng CPU khỏi việc "chép từng byte"

### 2.1. Bên trong Cortex-M khi có ngắt xảy ra
Khi một sự kiện khẩn cấp xuất hiện (ví dụ cảm biến quá dòng kích hoạt), lõi Cortex-M4F phản ứng nhanh như chớp:
- **Độ trễ vào ngắt:** Chỉ **12 chu kỳ xung nhịp** khi không có wait state Flash — ở 180 MHz tức là **$67\text{ ns}$**! Phần cứng tự động đẩy khung ngăn xếp gồm **8 word (32 byte)** lên stack (hoặc **26 word** nếu tác vụ đang dùng thanh ghi số thực FPU) để không làm hỏng chương trình chính.
- **Tail-chaining:** Nếu vừa chạy xong ISR A mà ISR B đã chờ sẵn, CPU không tốn công khôi phục rồi lại cất stack; nó nhảy thẳng sang ISR B chỉ mất **6 chu kỳ**.
- **Ưu tiên NVIC (Nested Vectored Interrupt Controller):** Quy tắc vàng dễ nhầm nhất trên ARM Cortex-M là **số càng nhỏ = ưu tiên càng cao** (`0` là mạnh nhất). STM32 có 4 bit ưu tiên (0–15), thực tế luôn chọn **nhóm 4 (chỉ preemption)** để dễ quản lý.
- **Che ngắt (`PRIMASK` vs `BASEPRI`):** `PRIMASK` bịt tai CPU với mọi ngắt (kể cả vòng điều khiển dòng 20 kHz), còn `BASEPRI` chỉ che các ngắt có mức ưu tiên yếu hơn hoặc bằng một ngưỡng định trước — đây là vũ khí bí mật của FreeRTOS.
- **Ba tầng cờ để một ngắt thực sự chạy được:** (1) Cờ trạng thái của ngoại vi bật lên, (2) Bit enable ngắt bên trong ngoại vi được bật, và (3) Kênh ngắt + mức ưu tiên tại NVIC được bật. Thiếu một trong ba tầng là ngắt im lìm.

### 2.2. Tại sao 1 Mbaud bắt buộc phải dùng DMA?

![Ngắt từng byte CPU quá tải vs DMA Circular Ping-Pong](images/mc-real-dma-pingpong.svg)

Công thức tải CPU do ngắt:
$$U_{\text{ISR}} = f_{\text{ngắt}} \times t_{\text{ISR}}$$
- Ở UART **115200 baud** (8N1 = 10 bit/byte → 11 520 byte/s), nếu mỗi lần vào ISR nhận 1 byte tốn $2\,\mu\text{s}$, CPU mất $11\,520 \times 2\,\mu\text{s} \approx 2{,}3\%$ — chấp nhận được.
- Nhưng khi nâng tốc độ giao tiếp với LiDAR hoặc máy tính lên **1 Mbaud** (100 000 byte/s), tải ISR nhảy vọt lên **$20\%$ CPU** chỉ để làm công việc chân tay là bốc từng byte từ thanh ghi UART cất vào mảng RAM!
- **DMA Circular + Nửa/Đầy bộ đệm (Ping-Pong):**
  - Giao cho bộ điều khiển **DMA** tự động bốc dữ liệu từ ADC/UART đổ thẳng vào mảng RAM vòng tròn (ví dụ 512 mẫu ở 10 kHz).
  - Khi DMA ghi đầy **nửa đầu (256 mẫu)**, nó bắn 1 ngắt **Half-Transfer (HT)**. CPU thong thả xử lý nửa A trong khi DMA âm thầm ghi tiếp vào nửa B.
  - CPU có trọn vẹn $\frac{N}{2 f_s} = \frac{512}{2 \times 10\,000} = 25{,}6\text{ ms}$ để lọc tín hiệu và tính toán — tải ngắt giảm hàng trăm lần!
- **Nhận gói UART độ dài thay đổi (như gói GPS NMEA hay lệnh ROS):** Kết hợp **DMA Circular + ngắt IDLE line** (báo khi đường RX im lặng hơn 1 ký tự — dấu hiệu kết thúc trọn vẹn 1 gói tin).
- **Cảnh báo Cache trên Cortex-M7 / STM32H7:** M7 có bộ nhớ đệm D-Cache nằm giữa CPU và SRAM, còn DMA lại đi thẳng vào SRAM.
  - Trước khi DMA **đọc** RAM để gửi ra ngoài → CPU phải **Clean D-Cache** (đẩy dữ liệu mới từ cache xuống SRAM).
  - Sau khi DMA **ghi** dữ liệu mới vào RAM → CPU phải **Invalidate D-Cache** (bỏ bản cũ trong cache để đọc lại từ SRAM). Luôn căn bộ đệm theo bội số dòng cache **32 byte**!
- **Quy tắc bất di bất dịch:** Biến dùng chung giữa ISR và chương trình chính bắt buộc khai báo `volatile`, nhưng `volatile` **không tạo tính nguyên tử** (vẫn cần vùng găng hoặc `LDREX`/`STREX` cho thao tác đọc–sửa–ghi). ISR phải siêu ngắn: xóa cờ, chép dữ liệu, báo task rồi thoát ngay.

---

## 3. Giao tiếp nối tiếp: Hệ thần kinh nối MCU với cảm biến & cơ cấu chấp hành

![Hệ thống Bus nối tiếp trên Bo điều khiển Robot tự hành](images/mc-real-serial-buses.svg)

Mỗi bus trên bo mạch robot được sinh ra cho một nhiệm vụ vật lý khác nhau — không có bus nào "tốt nhất cho mọi việc":

| Bus | Dây & Tốc độ | Vai trò thật trên Robot | Điểm sống còn cần nhớ |
|---|---|---|---|
| **UART** | TX, RX (+ GND); 9600 – vài Mbaud | Debug console, nhận dữ liệu GPS / LiDAR 2D | Không có dây xung nhịp; hai đầu phải khớp baud dưới 3–4% |
| **RS-485** | Cặp vi sai A/B; tới 10 Mbit/s, xa tới 1200 m | Kéo dây dài xuống các driver động cơ Modbus | Bán song công (cần chân `DE`), bắt buộc gắn trở đầu cuối **120 Ω** hai đầu bus |
| **SPI** | SCK, MOSI, MISO, CS; 1–50 MHz | Đọc IMU 6 trục ở 1 kHz, Flash ngoài, màn hình nhanh | Song công siêu tốc; mỗi slave tốn 1 chân CS; khớp đúng 4 chế độ `CPOL/CPHA` |
| **I²C** | SDA, SCL (cực máng hở); 100k / 400k / 1 MHz | Đọc pin BMS, cảm biến nhiệt độ, OLED, EEPROM | Tiết kiệm chân (chung 2 dây, địa chỉ 7 bit), có bit ACK, cần điện trở kéo lên $R_p$ |
| **CAN / CAN FD** | Cặp vi sai CANH/CANL; 125k–1 Mbit/s (FD tới 5–8 Mbit/s) | Xương sống kết nối MCU – BMS – Nút dừng khẩn – PC | Phân xử theo ID không va chạm, có CRC & tự động phát lại |

### 3.1. UART và sai số Baudrate

![Khung UART 8N1](../images/mc-uart.svg)

- Khung **8N1** gồm 1 bit Start + 8 bit dữ liệu + 1 bit Stop = **10 bit cho mỗi byte**. Vì thế 115 200 baud thực tế chở tối đa $115\,200 / 10 = 11\,520\text{ byte/s}$.
- Vì không có dây clock, bộ thu tự đếm thời gian để lấy mẫu ở **giữa mỗi bit**. Nếu tốc độ hai bên lệch nhau quá **3–4%**, đến bit Stop (bit thứ 10) điểm lấy mẫu bị trôi hẳn sang bit kế tiếp gây lỗi khung (*Framing Error*). Do đó luôn giữ sai số mỗi phía **dưới 2%**.
- **Ví dụ số:** Clock ngoại vi 16 MHz, oversampling 16, cần 115 200 baud: $\text{USARTDIV} = \frac{16\,000\,000}{16 \times 115\,200} = 8{,}68$. Thanh ghi STM32 ghi phần lẻ theo bội $1/16$, gần nhất là $8 + 11/16 = 8{,}6875$ → baud thực đạt 115 108, sai số chỉ $-0{,}08\%$ (quá an toàn).

### 3.2. SPI và 4 chế độ CPOL / CPHA
- **CPOL (Clock Polarity):** Mức logic của dây SCK khi rảnh (`0` = mức thấp, `1` = mức cao).
- **CPHA (Clock Phase):** Lấy mẫu dữ liệu ở cạnh đầu tiên (`0`) hay cạnh thứ hai (`1`) của xung clock.
- Kết quả: **Mode 0** `(0,0)` và **Mode 3** `(1,1)` đều lấy mẫu ở **cạnh lên**; **Mode 1** `(0,1)` và **Mode 2** `(1,0)` lấy mẫu ở **cạnh xuống**. Đọc datasheet IMU mà cấu hình lệch 1 bit Mode là dữ liệu nhận về toàn dịch bit vô nghĩa!

### 3.3. Điện trở kéo lên I²C — Vì sao dây dài lại tự nhiên mất kết nối?
Chân I²C là **cực máng hở (open-drain)**: thiết bị chỉ có thể kéo đường dây xuống mức 0 (GND), còn khi muốn lên mức 1 (3,3 V), nó thả nổi để điện trở kéo lên $R_p$ nạp điện cho tụ ký sinh $C_b$ của đường mạch (xem nửa phải hình trên).
$$\frac{V_{DD} - V_{OL,\max}}{I_{OL}} \le R_p \le \frac{t_r}{0{,}8473\,C_b}$$
- **Ví dụ số (Fast Mode 400 kHz, $V_{DD} = 3{,}3\text{ V}$, $V_{OL,\max} = 0{,}4\text{ V}$, $I_{OL} = 3\text{ mA}$, $C_b = 200\text{ pF}$, $t_r \le 300\text{ ns}$):**
  - Quá nhỏ ($R_p < 967\,\Omega$): Chân MCU không đủ dòng kéo dây xuống hẳn 0 V.
  - Quá lớn ($R_p > 1{,}77\text{ k}\Omega$): Cạnh lên bị bo tròn như đường cong đỏ nét đứt, chưa kịp đạt $0{,}7\,V_{DD}$ thì xung clock tiếp theo đã tới → cảm biến trả về NACK!
  - **Chọn chuẩn:** $1{,}2\text{ – }1{,}5\text{ k}\Omega$. (Mỗi byte I²C tốn 9 xung gồm cả ACK, nên đọc 2 byte thanh ghi ở 400 kHz tốn khoảng $120\,\mu\text{s}$).

### 3.4. CAN: Bus công nghiệp không sợ va chạm
- Mỗi bit CAN được chia thành các lượng tử thời gian (*time quanta* — tq): **SYNC (1 tq) + PROP + PHASE1 + PHASE2**, với điểm lấy mẫu đặt ở **75–87,5%** độ rộng bit để bù trễ lan truyền trên dây dài.
- Khung chuẩn chở 8 byte dữ liệu dài **111 bit** (tính cả khoảng nghỉ), và có thể phình tối đa lên **135 bit** khi bộ phát phải chèn thêm bit đảo (*bit stuffing*) để duy trì đồng bộ clock.
- **Ví dụ số ở 500 kbit/s:** Một khung xấu nhất tốn $135 / 500\,000 = 270\,\mu\text{s}$ (tối đa ~3700 khung/giây). Trong thực tế robot, luôn giữ **tải bus dưới 50–70%** để các gói ID ưu tiên thấp (như log pin) không bị các gói ID ưu tiên cao (như lệnh phanh khẩn) đè đến mức trễ hạn. Chiều dài cáp tối đa giảm theo tốc độ: **40 m** @ 1 Mbit/s, **100 m** @ 500 kbit/s, **500 m** @ 125 kbit/s.

---

## 4. Bộ nhớ và khởi động: Chuyện gì xảy ra trong mili-giây đầu tiên khi bật nguồn?

![Bản đồ Bộ nhớ Flash SRAM, Trình tự Khởi động và Stack MSP PSP](images/mc-real-memory-boot.svg)

Khi bạn cấp nguồn 24 V cho robot, trước khi dòng code đầu tiên trong `main()` được chạy, vi điều khiển đã âm thầm hoàn tất cả một quy trình khởi động bài bản:
1. **Phần cứng tự đọc bảng `.isr_vector`** ở đầu Flash (`0x0800_0000`): nạp word đầu tiên vào con trỏ ngăn xếp chính **MSP**, rồi nhảy tới địa chỉ ở word thứ hai là `Reset_Handler`.
2. **Chép `.data` từ Flash sang SRAM:** Biến toàn cục có giá trị khởi tạo (ví dụ `float kp = 1.5f;`) phải được lưu giá trị gốc `1.5f` trên Flash (không mất khi tắt điện), nhưng khi chạy phải nằm trên SRAM để sửa được. `Reset_Handler` làm nhiệm vụ chép mảng này sang RAM.
3. **Xóa sạch `.bss` về 0:** Mọi biến toàn cục không gán giá trị đầu (như mảng buffer DMA 4 KB) chỉ cần ghi kích thước, khởi động xong `Reset_Handler` điền toàn số `0` vào vùng RAM đó.
4. **Cấu hình xung nhịp (PLL lên 180 MHz) → nhảy vào `main()`.**

### 4.1. Hai con trỏ ngăn xếp MSP vs PSP và bài toán đo Stack bằng Watermark
- **MSP (Main Stack Pointer):** Dành riêng cho hệ điều hành và mọi **ISR**.
- **PSP (Process Stack Pointer):** Mỗi task FreeRTOS được cấp một mảng stack riêng nằm trong Heap (hoặc mảng static) và dùng PSP. Nhờ tách bạch, ngắt hệ thống không làm phình stack của từng task.
- **Đừng bao giờ đoán dung lượng Stack!** Công thức ước lượng ban đầu là: *đường gọi hàm sâu nhất + khung ngắt (nếu dùng chung) + biên an toàn 25–50%*. Sau đó chạy robot ở kịch bản nặng nhất và gọi `uxTaskGetStackHighWaterMark()` — FreeRTOS điền sẵn mã mẫu `0xA5` vào stack lúc tạo task và kiểm tra xem stack đã từng chạm sâu tới mức nào.
- **Căn hàng bộ nhớ (Alignment):** Truy cập biến 32 bit ở địa chỉ lẻ (ví dụ ép kiểu con trỏ vào giữa một mảng `uint8_t` của gói tin mạng hoặc dùng struct `__attribute__((packed))`) có thể gây **HardFault** hoặc giảm mạnh hiệu năng trên lõi ARM. Hãy dùng `memcpy` vào biến cục bộ đã căn hàng thay vì ép kiểu con trỏ trực tiếp!

---

## 5. RTOS: Đồng bộ, chia sẻ dữ liệu và bài toán Đảo ưu tiên

![Kiến trúc FreeRTOS trên Robot: Ngưỡng Ngắt, Queue, Notification và Mutex](images/mc-real-rtos-sync.svg)

### 5.1. Chọn đúng công cụ đồng bộ trong FreeRTOS

| Cơ chế | Dùng khi nào trên Robot? | Lưu ý sống còn |
|---|---|---|
| **Task Notification** | DMA IMU báo xong dữ liệu cho đúng 1 Task Điều khiển | Nhanh và tốn ít RAM nhất trong FreeRTOS (tích hợp sẵn trong TCB của task) |
| **Queue** | CAN RX ISR đẩy gói lệnh vận tốc `(vx, wz)` sang Task Điều khiển | Sao chép dữ liệu **theo giá trị** (an toàn bộ nhớ); nếu chỉ gửi con trỏ tới buffer lớn thì phải tự quản lý vòng đời tránh ghi đè |
| **Semaphore (nhị phân/đếm)** | Báo sự kiện hoặc đếm số slot tài nguyên khả dụng | **Không có khái niệm chủ sở hữu**, không có kế thừa ưu tiên |
| **Mutex** | Khóa bus SPI/I²C dùng chung giữa Task Điều khiển và Task Telemetry | Có **kế thừa ưu tiên**; **TUYỆT ĐỐI KHÔNG dùng trong ISR** (vì ISR không thể ngủ chờ khóa!) |
| **Event Group** | Task Khởi động chờ đồng thời 3 bit: `IMU_OK & BMS_OK & LIDAR_OK` | Mỗi bit quy ước một trạng thái của hệ thống |
| **Vùng găng (Critical Section)** | Cập nhật 2–3 biến chia sẻ cực ngắn | Che ngắt bằng `BASEPRI` → giữ cực ngắn (vài µs) để không tăng độ trễ ngắt toàn hệ |

### 5.2. Đảo ưu tiên (Priority Inversion) & Kế thừa ưu tiên (Priority Inheritance)

![Đảo ưu tiên và kế thừa ưu tiên](../images/mc-inversion.svg)

Hãy hình dung sự cố kinh điển từng làm tàu tự hành **Mars Pathfinder** liên tục reset trên sao Hỏa:
- **Tình huống (hình trên):** Task ưu tiên thấp **L** (đọc log pin) đang giữ khóa bus I²C. Task ưu tiên cao **H** (an toàn/điều khiển) cần bus I²C nên phải đứng chờ L. Đúng lúc đó, Task ưu tiên trung bình **M** (vẽ màn hình/telemetry, không cần I²C) tỉnh dậy và **chiếm quyền CPU của L**! Kết quả: L không chạy được để trả khóa, kéo theo H bị treo vô thời hạn trong khi M ung dung chạy!
- **Giải pháp của Mutex (hình dưới):** Ngay khi H phải chờ Mutex mà L đang nắm, RTOS tạm thời **nâng ưu tiên của L lên ngang bằng H**. M không thể chen ngang được nữa; L chạy vèo xong đoạn găng, trả Mutex rồi quay về mức thấp, và H lập tức nhận khóa chạy tiếp!

### 5.3. Ba nguyên tắc thực chiến khác của FreeRTOS
1. **Ranh giới `configMAX_SYSCALL_INTERRUPT_PRIORITY` (xem nửa trái hình `mc-real-rtos-sync.svg`):**
   - Các ngắt có ưu tiên **mạnh hơn** ngưỡng này (ví dụ mức 0–4) **không bao giờ bị FreeRTOS che**, đảm bảo độ trễ cố định cho vòng điều khiển dòng 20 kHz, nhưng **cấm gọi bất kỳ API nào của FreeRTOS**.
   - Các ngắt **yếu hơn hoặc bằng** ngưỡng này (mức 5–15) được phép gọi duy nhất các hàm kết thúc bằng **`FromISR`** (như `xQueueSendFromISR`).
2. **`vTaskDelayUntil` vs `vTaskDelay`:**
   - Vòng PID cần chạy đúng chu kỳ $1\text{ ms}$ (1000 Hz) phải dùng **`vTaskDelayUntil`** (tính mốc thức dậy tuyệt đối từ lần trước, không bao giờ trôi pha).
   - `vTaskDelay(n)` tính từ lúc gọi hàm (nếu thân vòng lặp tốn $0{,}4\text{ ms}$ thì chu kỳ thực bị trôi thành $1{,}4\text{ ms}$!). Hơn nữa `vTaskDelay(1)` có thể chỉ ngủ gần $0\text{ ms}$ nếu gọi ngay sát mép tick kế tiếp.
3. **Tránh Deadlock:** Nếu hai task cùng cần Mutex A (SPI) và Mutex B (Flash), **mọi task phải luôn khóa A trước rồi mới khóa B**, luôn đặt timeout thay vì `portMAX_DELAY` vô hạn và ghi log lỗi nếu hết giờ chờ. *(Xem thêm phân tích lập lịch RM/EDF ở [mục 7 của cheatsheet 11](../11-toan-roi-rac-thuat-toan.md)).*

---

## 6. Công suất và Watchdog: Giúp nút cảm biến sống 2 năm & tự cứu khi treo

![Chu kỳ ngủ tiết kiệm Pin, Watchdog IWDG và Phân lớp BSP](images/mc-real-power-bsp.svg)

### 6.1. Công suất CMOS và bài toán tối ưu dòng ngủ
- **Công suất động CMOS:** $P = \alpha C V^2 f$. Chú ý số mũ **bình phương ở điện áp $V^2$**: giảm điện áp lõi (ví dụ từ 3,3 V xuống 1,8 V) giúp tiết kiệm năng lượng gấp đôi so với việc giảm tần số $f$ cùng tỉ lệ!
- **Dòng trung bình theo chu kỳ làm việc (Duty Cycle $D$):**
  $$I_{\text{tb}} = D \cdot I_{\text{chạy}} + (1 - D) \cdot I_{\text{ngủ}}$$
- **Ví dụ số (nửa trái hình trên):** Một nút cảm biến không dây gắn trên giá hàng nhà kho thức dậy **10 ms mỗi giây** ($D = 1\%$) ăn $10\text{ mA}$, còn lại 990 ms ngủ sâu ăn $5\,\mu\text{A}$:
  $$I_{\text{tb}} = 0{,}01 \times 10\text{ mA} + 0{,}99 \times 0{,}005\text{ mA} \approx 0{,}105\text{ mA}$$
  - Với pin 2000 mAh, lý thuyết chạy được $\frac{2000}{0{,}105} \approx 19\,000\text{ giờ}$ (hơn 2 năm; nhân thêm hệ số thực tế 0,7–0,8 cho tự xả và nhiệt độ vẫn được ~1,5 năm).
  - **Bài học đắt giá:** Khi $D$ nhỏ, **dòng ngủ quyết định tất cả**! Nếu quên tắt một điện trở kéo lên hay 1 chân GPIO rò dòng làm $I_{\text{ngủ}}$ tăng từ $5\,\mu\text{A}$ lên $50\,\mu\text{A}$, $I_{\text{tb}}$ tăng lên $0{,}15\text{ mA}$ và thời lượng pin tụt gần một nửa!

### 6.2. Independent Watchdog (IWDG) — "Chó canh cổng" và cái bẫy dao động LSI
$$\text{Timeout IWDG} = \frac{\text{prescaler} \times (\text{reload} + 1)}{f_{\text{LSI}}}$$
- IWDG chạy bằng bộ dao động nội tốc độ thấp độc lập **LSI** (danh định 32 kHz) nên dù thạch anh chính HSE chết hay CPU treo vòng lặp vô hạn, IWDG vẫn đếm về 0 và **reset toàn bộ vi điều khiển** để cứu robot.
- **Ví dụ số:** Đặt $\text{prescaler} = 64, \text{reload} = 499$ với $f_{\text{LSI}} = 32\text{ kHz}$ → timeout danh định đúng **$1{,}0\text{ s}$**.
- **Cái bẫy trong datasheet STM32F4:** LSI rất kém chính xác, tần số thực tế dao động từ **17 kHz đến 47 kHz** tùy con chip và nhiệt độ! Do đó timeout thực có thể rơi vào khoảng **$0{,}68\text{ s}$ đến $1{,}88\text{ s}$**.
  - **Quy tắc thiết kế:** Luôn tính chu kỳ "cho ăn" (*kick/feed*) theo **trường hợp ngắn nhất ($0{,}68\text{ s}$)** (ví dụ cho ăn mỗi $300\text{ ms}$).
  - **Sai lầm chí mạng:** Đừng bao giờ cho ăn watchdog bên trong một Timer ISR! Nếu toàn bộ các task FreeRTOS bị deadlock đứng hình nhưng ngắt timer vẫn đều đặn chạy, ISR sẽ cứ hồn nhiên cho watchdog ăn và robot bị liệt hoàn toàn mà không bao giờ tự reset. Hãy chỉ cho ăn khi **mọi task quan trọng đều đã báo cờ "còn sống"** (*heartbeat*)!

---

## 7. BSP (Board Support Package): Tách biệt bảng mạch khỏi phần mềm

Khi dự án robot chuyển từ mạch thử nghiệm **Rev1** (LED ở PA5, thạch anh 8 MHz, CS IMU ở PB12) sang mạch sản xuất **Rev2** (LED ở PC13, thạch anh 25 MHz, CS IMU ở PA4), một firmware viết tốt **không bao giờ sửa một dòng code nào trong Application hay Driver chip** — mọi khác biệt chỉ nằm gọn trong thư mục **BSP** (nửa phải hình `mc-real-power-bsp.svg`).

| Thuộc BSP (phụ thuộc bảng mạch PCB) | KHÔNG thuộc BSP (phụ thuộc chip hoặc bài toán) |
|---|---|
| Bảng ánh xạ chân theo chức năng (`LED_STATUS` = PA5, `RS485_DE` = PB1) | Thanh ghi ngoại vi bên trong chip (thuộc HAL/LL driver) |
| Phần cứng tạo clock (thạch anh HSE mấy MHz, dùng tinh thể hay bypass) | Thuật toán PID, bộ lọc Kalman, state machine, giao thức truyền tin |
| Địa chỉ I²C, chân CS của các IC hàn trên mạch | Logic quyết định lúc nào bật/tắt động cơ hay còi |
| Mức logic an toàn của từng ngõ ra khi reset | Thông số hiệu chuẩn cảm biến lưu trong Flash |

- **Thứ tự sống còn của `board_init()`:**
  1. Đưa mọi ngõ ra nguy hiểm (cầu H động cơ, rơ-le phanh, đèn laser) về **mức an toàn trước hết** (ghi thanh ghi mức `ODR` trước, rồi mới chuyển chế độ chân sang `Output`).
  2. Cấu hình xung nhịp (đặt wait state cho Flash trước khi tăng tốc, chờ PLL ổn định, có đường lùi về HSI nếu thạch anh chết).
  3. Khởi tạo các chân GPIO còn lại và ngoại vi cấp board cần dùng sớm (UART log, watchdog).
- **Mẹo kiểm thử tự động:** Đặt bảng chân trong mảng `const` đặt tên theo **chức năng** (không đặt tên theo nhãn in trên mạch như `PIN_J3_2`). Khi đó bạn có thể viết unit test chạy trên PC (host) để kiểm tra tự động: *không có 2 chức năng nào cấu hình trùng chân, và 100% chân Output đều có khai báo mức an toàn*.
- **Phân biệt thuật ngữ:** "BSP" trên STM32Cube là thư mục `Drivers/BSP`, trên Zephyr RTOS là `boards/`, còn trên Embedded Linux là trọn bộ bootloader + kernel + Device Tree của bo mạch đó.

---

## 8. Lỗi hay gặp trong thực chiến (Và hậu quả thật trên bo mạch Robot)

![Bẫy thực chiến: Thiếu volatile, Read-Modify-Write không nguyên tử và Reset Cầu H](images/mc-real-pitfalls-race.svg)

| Lỗi thường gặp | Chuyện gì xảy ra trên Robot? | Cách phòng tránh đúng |
|---|---|---|
| **Không xóa cờ ngắt ở ngoại vi** | Vừa thoát ISR, NVIC thấy cờ vẫn bật nên nhảy vào lại ngay lập tức → chương trình chính đứng hình hoàn toàn. | Luôn xóa cờ ngắt ngoại vi ở đầu ISR (và đọc lại thanh ghi nếu cần đồng bộ bus). |
| **Gọi API RTOS từ ngắt ưu tiên cao hơn ngưỡng syscall** | Phá hỏng danh sách hàng đợi của kernel ngẫu nhiên, chạy vài tiếng mới HardFault không rõ nguyên nhân. | Bật `configASSERT()` khi phát triển; đặt ưu tiên ngắt gọi `*FromISR` yếu hơn hoặc bằng `configMAX_SYSCALL_INTERRUPT_PRIORITY`. |
| **Thiếu `volatile` hoặc vùng găng cho biến dùng chung** | Debug `-O0` chạy ngon, bật tối ưu `-O2` biến mất vòng chờ; hoặc phép `count++` bị ISR chen ngang làm mất xung encoder (hình trên, bên trái). | Khai báo `volatile` cho biến chia sẻ với ISR; bọc thao tác đọc–sửa–ghi bằng vùng găng ngắn hoặc `LDREX`/`STREX` (`<stdatomic.h>`). |
| **Đổi `CCR` khi tắt Preload** | Xung PWM bị kẹt mức cao trọn 1 chu kỳ, gây gai dòng mạnh làm giật bánh xe hoặc kích hoạt bảo vệ quá dòng. | Luôn bật `ARPE` và `OCxPE` cho mọi kênh PWM điều khiển động cơ. |
| **Điện trở kéo lên I²C quá yếu (ví dụ 10 kΩ cho 400 kHz)** | Chạy trên bàn ngắn thì được, nối dây dài thêm 20 cm hay gắn thêm 1 cảm biến là treo bus I²C. | Tính $R_p$ theo công thức NXP UM10204 và soi cạnh lên bằng oscilloscope. |
| **Quên quản lý D-Cache khi dùng DMA trên Cortex-M7/H7** | DMA đã chép xong gói cảm biến mới vào SRAM nhưng CPU vẫn đọc lại dữ liệu cũ rích nằm trong Cache! | Căn buffer theo bội 32 byte; `Clean` trước DMA TX, `Invalidate` sau DMA RX (hoặc đặt buffer ở vùng non-cacheable qua MPU). |
| **Ước lượng Stack bằng cảm giác** | Tràn stack âm thầm ghi đè sang biến toàn cục hoặc stack của task bên cạnh → lỗi xuất hiện ở nơi hoàn toàn không liên quan. | Bật `configCHECK_FOR_STACK_OVERFLOW = 2` và đo thực tế bằng `uxTaskGetStackHighWaterMark()`. |
| **Bật chân PWM là Output rồi mới ghi mức an toàn** | Tạo một xung giật ngắn trên cầu H ngay khoảnh khắc cấp nguồn → robot tự nhích bánh lúc khởi động (hình trên, bên phải). | Ghi thanh ghi mức an toàn `ODR` trước, rồi mới cấu hình `MODER = Output`; kèm trở kéo xuống ngoài phần cứng. |
| **Rải `#ifdef BOARD_V2` khắp Driver và Application** | Chỉ cần thêm board Rev3 là code rối tung, sửa một chỗ vỡ ba chỗ. | Gom 100% khác biệt phần cứng bảng mạch vào lớp **BSP**. |

---

## Tóm lại một câu cho mỗi chương

1. **Timer, PWM & Encoder:** Chọn PSC nhỏ nhất để đạt độ phân giải PWM mịn nhất, luôn bật Preload và Dead-time để bảo vệ cầu H, dùng Encoder x4 và đo chu kỳ khi xe bò chậm.
2. **Ngắt & DMA:** Giữ ISR siêu ngắn (67 ns latency ở 180 MHz) và giao việc bốc dữ liệu tốc độ cao cho DMA Circular Ping-Pong (kèm Clean/Invalidate D-Cache trên Cortex-M7).
3. **Giao tiếp nối tiếp:** Chọn SPI cho IMU siêu tốc, I²C (tính kỹ $R_p$) cho cảm biến phụ, RS-485/CAN vi sai cho dây dài chống nhiễu và giữ tải CAN dưới 50–70%.
4. **Bộ nhớ & Khởi động:** `Reset_Handler` nạp MSP, chép `.data` từ Flash sang RAM, xóa `.bss` rồi mới vào `main()`; luôn đo stack PSP từng task bằng watermark thay vì đoán.
5. **RTOS & Đồng bộ:** Dùng Notification/Queue truyền sự kiện từ ISR (dưới ngưỡng syscall), dùng Mutex (kế thừa ưu tiên) để chống đảo ưu tiên, và dùng `vTaskDelayUntil` giữ chu kỳ điều khiển không trôi.
6. **Công suất & Watchdog:** Khi ngủ sâu chiếm 99% thời gian, dòng ngủ quyết định tuổi thọ pin; luôn tính timeout IWDG theo tần số LSI xấu nhất và chỉ cho ăn khi mọi task đều báo sống.
7. **BSP:** Gom mọi thứ thay đổi theo bảng mạch PCB vào BSP và khởi tạo mức an toàn trước khi bật Output để Application và Driver chip giữ nguyên không đổi.
8. **Lỗi hay gặp:** Xóa cờ ngắt, bảo vệ tính nguyên tử cho biến chia sẻ, bật `configASSERT` và quản lý Cache/Preload/Stack bài bản sẽ loại bỏ 90% lỗi "ma ám" trong hệ thống nhúng.
