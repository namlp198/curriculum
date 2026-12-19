# 14. Vi điều khiển, ngoại vi và RTOS

> **Dùng nhiều ở:** Embedded Systems ([Module 10](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/10-Interrupt-and-Exception.md), [11](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/11-Timer-PWM-and-Encoder.md), [11A](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/11A-DMA-Fundamentals.md), [13](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/03-STM32-Low-Level/13-Serial-and-Fieldbus.md), [17](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/04-Firmware-Engineering/17-FreeRTOS.md), [18](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/05-Advanced-Embedded/18-High-Performance-and-Low-Power.md)), SLAM & Nav2 ([6.1](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/06-system-integration/lessons/6.1-may-tinh-nhung-va-trien-khai.md)), Computer Vision ([3.3](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/03-camera-imaging/lessons/3.3-camera-interfaces.md)).
>
> **Đọc trước:** [11. Bù hai và lập lịch thời gian thực](11-toan-roi-rac-thuat-toan.md), [05. Mạch điện](05-mach-dien-tin-hieu-tuong-tu.md).
>
> **Ví dụ số** dùng STM32F4 (Cortex-M4F) như giáo trình Embedded; tên thanh ghi theo ST (STMicroelectronics).

## 1. Timer, PWM và encoder

$$
f_{update} = \frac{f_{timer}}{(\mathrm{PSC} + 1)(\mathrm{ARR} + 1)}, \qquad \text{duty} = \frac{\mathrm{CCR}}{\mathrm{ARR} + 1}, \qquad \text{độ phân giải} = \log_2(\mathrm{ARR} + 1)\ \text{bit}
$$

![Bộ đếm, ngưỡng CCR và xung PWM](images/mc-pwm.svg)

*Đếm lên (căn cạnh): đầu ra ở mức cao khi CNT (Counter register) < CCR (Capture/Compare Register). Đếm lên–xuống (căn giữa) cho cùng ARR (Auto-Reload Register) thì tần số giảm một nửa, xung đối xứng quanh giữa chu kỳ.*

| Nội dung | Ghi nhớ |
|---|---|
| Chọn PSC (Prescaler register) | PSC nhỏ nhất sao cho ARR ≤ 65535 (timer 16 bit): nhiều mức duty nhất |
| Preload (ARPE (Auto-Reload Preload Enable), OCxPE) | CCR, ARR mới chỉ có hiệu lực ở update event kế tiếp: không có chu kỳ lỗi |
| Dead-time (cầu H, BLDC (Brushless DC)) | Chèn khoảng cả hai khóa cùng tắt để tránh ngắn mạch qua nửa cầu |
| Encoder chế độ x4 | $4 \times \mathrm{PPR}$ xung mỗi vòng; tốc độ $= \dfrac{\Delta\mathrm{CNT}}{4\,\mathrm{PPR}} \cdot \dfrac{60}{\Delta t}$ vòng/phút |
| Đo tốc độ chậm | Đo chu kỳ (input capture) thay vì đếm xung trong cửa sổ cố định |

**Ví dụ số.** Timer 90 MHz, cần PWM (Pulse-Width Modulation) 20 kHz: (PSC + 1)(ARR + 1) = 4500, chọn PSC = 0, ARR = 4499, độ phân giải ≈ 12,1 bit. Encoder 1000 PPR (Pulses Per Revolution), đọc mỗi 1 ms được ΔCNT = 200: 200 / 4000 × 60 / 0,001 = 3000 vòng/phút; độ phân giải tốc độ chỉ 15 vòng/phút mỗi xung.

## 2. Ngắt và DMA

| Nội dung | Cortex-M |
|---|---|
| Độ trễ vào ngắt | 12 chu kỳ khi không có wait state (67 ns ở 180 MHz), cộng lệnh đang chạy và wait state flash |
| Tail-chaining | 6 chu kỳ giữa hai ISR (Interrupt Service Routine) liên tiếp |
| Khung ngăn xếp tự động | 8 word (32 byte); 26 word nếu có ngữ cảnh FPU (Floating-Point Unit) |
| Ưu tiên | **Số nhỏ = ưu tiên cao**; STM32 có 4 bit, dùng nhóm 4 (chỉ preemption) |
| Che ngắt | PRIMASK (Priority Mask register) che tất cả; BASEPRI (Base Priority register) che từ một mức trở xuống (RTOS (Real-Time Operating System) dùng cách này) |
| Ba tầng cờ | Cờ của ngoại vi, bit enable của ngoại vi, enable và mức ưu tiên ở NVIC (Nested Vectored Interrupt Controller) |

**Tải CPU (Central Processing Unit) do ngắt:** $U_{ISR} = f_{ngắt} \times t_{ISR}$. UART (Universal Asynchronous Receiver-Transmitter) 115200 baud, ngắt mỗi byte: 11520 lần/s × 2 µs ≈ 2,3%. Ở 1 Mbaud con số thành 20%: chuyển sang DMA (Direct Memory Access).

| DMA | Cách dùng |
|---|---|
| Circular + nửa/đầy bộ đệm | CPU xử lý nửa này trong khi DMA ghi nửa kia; ngắt mỗi $N/2$ mẫu |
| Thời gian để xử lý một nửa | $N / (2 f_s)$: 512 mẫu ở 10 kHz cho 25,6 ms |
| Nhận UART độ dài thay đổi | DMA circular + ngắt IDLE line |
| Cache (Cortex-M7, H7) | Clean trước khi DMA đọc, invalidate sau khi DMA ghi; căn bộ đệm theo dòng cache 32 byte |

- Biến dùng chung giữa ISR và chương trình chính phải là `volatile`. `volatile` không làm thao tác thành nguyên tử: đọc–sửa–ghi vẫn cần vùng găng hoặc lệnh LDREX/STREX (Load-Exclusive / Store-Exclusive).
- ISR ngắn: xóa cờ, chép dữ liệu, báo cho task. Xử lý nặng đưa về task.

## 3. Giao tiếp nối tiếp

| Bus | Dây | Tốc độ điển hình | Đặc điểm |
|---|---|---|---|
| UART | TX (Transmit), RX (+ GND (Ground)) | 9600 baud – vài Mbaud | Không xung nhịp, hai bên phải cùng baud |
| RS-485 (Recommended Standard 485) | Cặp vi sai | Tới 10 Mbit/s, 1200 m ở tốc độ thấp | Nhiều nút, bán song công, cần trở đầu cuối 120 Ω |
| SPI (Serial Peripheral Interface) | SCK (Serial Clock), MOSI (Master Out, Slave In), MISO (Master In, Slave Out), CS (Chip Select) | 1–50 MHz | Song công, một master, mỗi slave một CS |
| I²C (Inter-Integrated Circuit) | SDA (Serial Data), SCL (Serial Clock Line) (cực máng hở) | 100 k / 400 k / 1 MHz | Địa chỉ 7 bit, có ACK (Acknowledge), cần điện trở kéo lên |
| CAN (Controller Area Network) | CANH, CANL | 125 k – 1 Mbit/s; CAN FD (CAN with Flexible Data-rate) tới 5–8 Mbit/s pha dữ liệu | Phân xử theo ID (Identifier), CRC (Cyclic Redundancy Check), tự động phát lại |

![Khung UART 8N1](images/mc-uart.svg)

**UART.** 8N1 tốn 10 bit cho mỗi byte: 115200 baud chở 11520 byte/s. Bộ thu lấy mẫu giữa bit, nên tổng sai lệch baud của hai phía phải dưới khoảng 3–4%; giữ mỗi phía dưới 2%. Ví dụ: 16 MHz, oversampling 16, cần 115200: USARTDIV = 8,68 → ghi 8,6875 (phần lẻ 11/16), baud thực 115108, sai số −0,08%.

| Chế độ SPI | CPOL (Clock Polarity) | CPHA (Clock Phase) | Lấy mẫu ở |
|---|---|---|---|
| 0 | 0 | 0 | Cạnh lên |
| 1 | 0 | 1 | Cạnh xuống |
| 2 | 1 | 0 | Cạnh xuống |
| 3 | 1 | 1 | Cạnh lên |

**Điện trở kéo lên I²C** (NXP UM10204):

$$
\frac{V_{DD} - V_{OL,max}}{I_{OL}} \le R_p \le \frac{t_r}{0{,}8473\,C_b}
$$

**Ví dụ số.** Fast mode: $t_r$ ≤ 300 ns, $C_b$ = 200 pF → $R_p$ ≤ 1,77 kΩ. Ở 3,3 V với $I_{OL}$ = 3 mA → $R_p$ ≥ 967 Ω. Chọn 1,2–1,5 kΩ. Mỗi byte tốn 9 xung (thêm ACK); đọc 2 byte thanh ghi ở 400 kHz mất khoảng 120 µs.

**CAN.** Một bit = SYNC (1 tq) + PROP + PHASE1 + PHASE2; điểm lấy mẫu 75–87,5%. Khung chuẩn 8 byte dài 111 bit (gồm khoảng nghỉ), tối đa 135 bit khi chèn bit nhiều nhất. Ở 500 kbit/s: 270 µs mỗi khung xấu nhất, khoảng 3700 khung/s. Giữ tải bus dưới 50–70% để các ID thấp ưu tiên không bị trễ. Độ dài bus gợi ý: 40 m ở 1 Mbit/s, 100 m ở 500 kbit/s, 500 m ở 125 kbit/s.

## 4. Bộ nhớ và khởi động

| Vùng | Nằm ở | Nội dung |
|---|---|---|
| `.isr_vector`, `.text`, `.rodata` | Flash | Bảng vector, mã, hằng |
| `.data` | Flash → chép sang RAM (Random-Access Memory) lúc khởi động | Biến toàn cục có giá trị đầu |
| `.bss` | RAM, xóa về 0 lúc khởi động | Biến toàn cục không có giá trị đầu |
| Heap, stack | RAM | Stack mọc xuống; MSP (Main Stack Pointer) cho ISR, PSP (Process Stack Pointer) cho task |

- Thứ tự khởi động: nạp MSP từ word đầu bảng vector → `Reset_Handler` → chép `.data`, xóa `.bss` → cấu hình clock → `main`.
- Dung lượng stack của task = đường gọi sâu nhất + khung ngắt nếu ISR dùng chung stack + biên an toàn 25–50%. Đo bằng watermark (`uxTaskGetStackHighWaterMark`), đừng đoán.
- Truy cập không căn hàng, `memcpy` sang con trỏ ép kiểu, struct `packed` gây HardFault hoặc chậm trên một số lõi.

## 5. RTOS: đồng bộ và chia sẻ dữ liệu

| Cơ chế | Dùng khi | Lưu ý |
|---|---|---|
| Queue | Chuyển dữ liệu giữa task, ISR → task | Sao chép theo giá trị; gửi con trỏ thì phải quản lý vòng đời |
| Semaphore nhị phân / đếm | Báo sự kiện, đếm tài nguyên | Không có chủ sở hữu, không kế thừa ưu tiên |
| Mutex | Bảo vệ tài nguyên dùng chung | Có kế thừa ưu tiên; **không** dùng trong ISR |
| Task notification | Báo cho một task cụ thể | Nhanh và nhẹ nhất trong FreeRTOS |
| Event group | Chờ nhiều điều kiện cùng lúc | Bit theo quy ước của dự án |
| Vùng găng | Đoạn rất ngắn | Che ngắt: làm tăng độ trễ ngắt của cả hệ |

![Đảo ưu tiên và kế thừa ưu tiên](images/mc-inversion.svg)

*Trên: L giữ mutex, H phải chờ, M chen vào chạy nên H bị trễ không giới hạn. Dưới: L được nâng lên mức của H cho tới khi trả mutex, H chỉ chờ phần găng của L.*

- ISR chỉ gọi API (Application Programming Interface) kết thúc bằng `FromISR`, và mức ưu tiên ngắt phải yếu hơn hoặc bằng `configMAX_SYSCALL_INTERRUPT_PRIORITY`. Ngắt mạnh hơn ngưỡng đó không bao giờ bị kernel che, dùng cho vòng điều khiển nhanh, nhưng không được gọi API RTOS.
- Task tuần hoàn dùng `vTaskDelayUntil` (chu kỳ cố định). `vTaskDelay(n)` tính từ lúc gọi nên chu kỳ bị trôi; `vTaskDelay(1)` có thể chờ gần 0 tới 1 tick.
- Deadlock: luôn lấy nhiều mutex theo cùng một thứ tự, đặt timeout và ghi lỗi khi hết thời gian chờ.
- Kiểm tra lập lịch được (RM (Rate Monotonic), EDF (Earliest Deadline First), thời gian đáp ứng): xem [mục 7 của cheatsheet 11](11-toan-roi-rac-thuat-toan.md).

## 6. Công suất và watchdog

| Nội dung | Công thức |
|---|---|
| Công suất động CMOS (Complementary Metal–Oxide–Semiconductor) | $P = \alpha C V^2 f$: hạ điện áp lợi gấp đôi hạ tần số |
| Dòng trung bình chu kỳ làm việc | $I_{tb} = D \cdot I_{chạy} + (1 - D) \cdot I_{ngủ}$ |
| Thời gian dùng pin | $\approx$ dung lượng / $I_{tb}$, nhân thêm hệ số 0,7–0,8 cho tự xả và nhiệt độ |
| Timeout IWDG (Independent Watchdog) | $\text{prescaler} \times (\text{reload} + 1) / f_{LSI}$ |

**Ví dụ số.** Thức 10 ms mỗi giây ở 10 mA, ngủ 5 µA: $I_{tb}$ ≈ 0,105 mA. Pin 2000 mAh dùng được khoảng 19000 giờ trên lý thuyết, tức hơn 2 năm, trước khi trừ hệ số thực tế. Dòng ngủ là yếu tố quyết định khi D nhỏ: 50 µA thay vì 5 µA làm thời gian giảm gần một nửa.

**Watchdog.** Prescaler 64, reload 499, LSI (Low-Speed Internal oscillator) danh định 32 kHz: timeout 1,0 s. LSI của STM32F4 dao động khoảng 17–47 kHz nên timeout thật là 0,68–1,88 s: đặt timeout theo trường hợp ngắn nhất. Chỉ "cho ăn" watchdog khi mọi task quan trọng đều báo còn sống, không cho ăn trong một ISR timer.

## 7. BSP: lớp phụ thuộc board

BSP (Board Support Package) gom những gì thay đổi khi đổi bảng mạch, để Application và driver chip không phải sửa.

| Thuộc BSP | Không thuộc BSP |
|---|---|
| Bảng chân theo chức năng (`LED_STATUS` = PA5, `RS485_DE` = PB1) | Cấu hình thanh ghi ngoại vi (driver) |
| Nguồn xung nhịp theo phần cứng (HSE bao nhiêu MHz, bypass hay thạch anh) | Giao thức, bộ lọc, state machine |
| Thiết bị gắn trên board (địa chỉ I²C, chân chọn chip) | Quyết định bật/tắt tải lúc chạy |
| Mức an toàn của ngõ ra lúc reset | Hiệu chuẩn lưu trong flash |

- **Thứ tự `board_init()`:** đưa ngõ ra nguy hiểm về mức an toàn trước hết (ghi mức, rồi mới đặt chế độ output) → clock (wait state flash, chờ clock ổn định, đường lùi về HSI (High-Speed Internal oscillator)) → chân còn lại → ngoại vi cấp board cần sớm.
- **Đặt tên theo chức năng**, không theo nhãn PCB; chân nằm trong bảng `const` để test host kiểm: không trùng chân, mọi ngõ ra có mức an toàn.
- **HAL (Hardware Abstraction Layer) hay LL (Low-Layer) điều khiển chip; BSP biết board.** Cùng chip, hai board khác nhau dùng chung driver nhưng khác BSP.
- Tên "BSP" còn chỉ thư mục `Drivers/BSP` của STM32Cube, thư mục `boards/` của Zephyr, hay cả gói bootloader, kernel, device tree của một board Linux nhúng: đọc tài liệu cần biết đang nói cái nào.

Chi tiết và danh sách đưa board mới lên: Module 14, Mục 3.6.

## 8. Lỗi hay gặp

- **Không xóa cờ ngắt ở ngoại vi.** ISR chạy lặp lại ngay khi thoát, chương trình chính đứng hình.
- **Gọi API RTOS từ ngắt có ưu tiên cao hơn ngưỡng syscall.** Hỏng cấu trúc kernel một cách ngẫu nhiên; bật `configASSERT` để bắt sớm.
- **Thiếu `volatile` hoặc vùng găng cho biến dùng chung.** Lỗi chỉ xuất hiện khi bật tối ưu hóa hoặc dưới tải.
- **Đổi CCR khi tắt preload.** Một chu kỳ PWM bất thường, gây gai dòng ở động cơ.
- **I²C kéo lên quá yếu.** Cạnh lên chậm, lỗi chỉ xuất hiện khi dây dài hoặc thêm thiết bị.
- **Quên quản lý cache với DMA trên Cortex-M7.** CPU đọc dữ liệu cũ dù DMA đã ghi xong.
- **Ước lượng stack bằng cảm giác.** Tràn stack ghi đè dữ liệu bên cạnh và gây lỗi ở nơi không liên quan.
- **Đặt chân PWM là output rồi mới ghi mức an toàn.** Xung ngắn trên cầu H ngay lúc reset.
- **Rải `#ifdef BOARD_X` trong driver và Application** thay vì đưa khác biệt vào BSP.

## Nguồn

1. J. Yiu, *The Definitive Guide to ARM Cortex-M3 and Cortex-M4 Processors*, 3rd ed., Newnes, 2014. Độ trễ ngắt, khung ngăn xếp, NVIC, BASEPRI.
2. STMicroelectronics, *RM0090 Reference Manual: STM32F405/415, STM32F407/417, STM32F427/437, STM32F429/439*: <https://www.st.com/resource/en/reference_manual/rm0090-stm32f405415-stm32f407417-stm32f427437-and-stm32f429439-advanced-armbased-32bit-mcus-stmicroelectronics.pdf>. Timer, USART, IWDG.
3. STMicroelectronics, *STM32F427xx/STM32F429xx Datasheet* (tần số LSI): <https://www.st.com/resource/en/datasheet/stm32f427vg.pdf>.
4. NXP, *UM10204: I²C-bus specification and user manual*, rev. 7, 2021: <https://www.nxp.com/docs/en/user-guide/UM10204.pdf>. Điện trở kéo lên, thời gian cạnh lên.
5. Bosch, *CAN Specification Version 2.0*, 1991; K. Tindell, A. Burns, A. Wellings, "Calculating Controller Area Network (CAN) Message Response Times", *Control Engineering Practice*, 1995: <https://doi.org/10.1016/0967-0661(95)00112-8>. Độ dài khung xấu nhất.
6. R. Barry, *Mastering the FreeRTOS Real Time Kernel*: <https://www.freertos.org/Documentation/02-Kernel/07-Books-and-manual/01-RTOS_book>. Queue, mutex, notification, `configMAX_SYSCALL_INTERRUPT_PRIORITY`.
7. L. Sha, R. Rajkumar, J. P. Lehoczky, "Priority Inheritance Protocols: An Approach to Real-Time Synchronization", *IEEE Transactions on Computers*, 1990: <https://doi.org/10.1109/12.57058>.
8. ARM, *Cortex-M7 Processor Technical Reference Manual* và AN4839 của ST (*Level 1 cache on STM32F7 and STM32H7*): <https://www.st.com/resource/en/application_note/an4839-level-1-cache-on-stm32f7-series-and-stm32h7-series-stmicroelectronics.pdf>.
