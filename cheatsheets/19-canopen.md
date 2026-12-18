# 19. CANopen: lớp ứng dụng trên CAN cho hệ thống nhúng

> **Dùng nhiều ở:** Embedded Systems ([Module 18A](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/05-Advanced-Embedded/18A-CANopen-for-Embedded.md), [Module 19](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/05-Advanced-Embedded/19-Bootloader-and-Firmware-Update.md), [Project 06](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/07-Project-Laboratory/Project-06-Bootloader.md), [Project 09](https://github.com/namlp198/embedded-systems-master-curriculum/blob/main/07-Project-Laboratory/Project-09-Robot-DCU.md)), Network ([11.2](https://github.com/namlp198/network-infrastructure-master-curriculum/blob/main/11-industrial-iot/lessons/11.2-giao-thuc-cong-nghiep-iot.md)).
>
> **Đọc trước:** [18. CAN bus chuyên sâu](18-can-bus.md) (khung, phân xử, bit timing, lỗi, tải bus), [11. CRC](11-toan-roi-rac-thuat-toan.md).
>
> **Quy ước:** số có tiền tố `0x` là thập lục phân; byte viết theo thứ tự trên dây; index và kích thước 4 byte là little-endian. "Nút" là thiết bị CANopen (node), "master" là nút điều khiển mạng. Ví dụ dùng node-ID 5 nếu không ghi khác.

## 1. CANopen là gì

CAN (Controller Area Network) chỉ định nghĩa khung, phân xử và lỗi. **CANopen** (CiA (CAN in Automation) 301) thêm phần còn thiếu: ý nghĩa của ID (Identifier), từ điển đối tượng để cấu hình thiết bị, dữ liệu thời gian thực có cấu hình PDO (Process Data Object), trạng thái mạng (NMT (Network Management), heartbeat), báo lỗi EMCY (Emergency), và file mô tả thiết bị EDS (Electronic Data Sheet).

| | CAN thô | CANopen | J1939 | UDS (Unified Diagnostic Services)/ISO-TP (ISO Transport Protocol) |
|---|---|---|---|---|
| ID nghĩa là | Tự quy ước | Chức năng + node-ID (11 bit) | PGN (Parameter Group Number) + địa chỉ (29 bit) | Địa chỉ chẩn đoán |
| Cấu hình thiết bị | Tự làm | OD (Object Dictionary) + SDO (Service Data Object) | PGN cấu hình riêng | DID (Data Identifier), routine |
| Dữ liệu chu kỳ | Tự đóng gói | PDO cấu hình được | PGN chu kỳ | Không |
| Thay thiết bị hãng khác | Không | Có (device profile) | Có (xe tải, máy công trình) | Không |
| Hợp với | 2 MCU (Microcontroller Unit) trên một bo | Máy công nghiệp, robot, servo | Xe tải, nông nghiệp | Chẩn đoán xe |

**Nên dùng** khi có nhiều nút của nhiều hãng, cần công cụ cấu hình sẵn, cần thời gian xác định trên bus dài. **Không nên** khi chỉ có vài tín hiệu cố định giữa hai MCU: chi phí là OD, stack, RAM (Random-Access Memory) và cấu hình.

## 2. COB-ID định sẵn

COB-ID (Communication Object Identifier) 11 bit = mã chức năng (4 bit cao) + node-ID (7 bit, 1–127). ID nhỏ thì ưu tiên cao.

| Đối tượng | COB-ID | Đối tượng | COB-ID |
|---|---|---|---|
| NMT | `0x000` | RPDO1 (Receive Process Data Object 1) / TPDO1 (Transmit Process Data Object 1) | `0x200` / `0x180` + ID |
| SYNC (Synchronization object) | `0x080` | RPDO2 / TPDO2 | `0x300` / `0x280` + ID |
| EMCY | `0x080` + ID | RPDO3 / TPDO3 | `0x400` / `0x380` + ID |
| TIME | `0x100` | RPDO4 / TPDO4 | `0x500` / `0x480` + ID |
| SDO server → client | `0x580` + ID | Heartbeat, boot-up | `0x700` + ID |
| SDO client → server | `0x600` + ID | LSS (Layer Setting Services) master → slave / slave → master | `0x7E5` / `0x7E4` |

- **Tên PDO theo góc nhìn của thiết bị:** TPDO là nút *phát*, RPDO là nút *nhận*.
- SDO và heartbeat có ID lớn nên ưu tiên **thấp hơn** PDO: truyền dữ liệu lớn bằng SDO làm chậm chính nó chứ không chặn điều khiển.
- Mỗi nút một node-ID. Hai nút cùng ID phát cùng COB-ID, gây lỗi bit/CRC (Cyclic Redundancy Check) hàng loạt thay vì thua phân xử bình thường.

**Ví dụ.** TPDO2 của node `0x25`: `0x280 + 0x25 = 0x2A5`. Heartbeat node 5: `0x705`.

## 3. Từ điển đối tượng (OD)

Mọi thứ nút cho ngoài thấy nằm trong OD: **index** 16 bit, **subindex** 8 bit, mỗi mục có kiểu và quyền (`ro`, `wo`, `rw`, `const`).

| Dải index | Dùng cho |
|---|---|
| `0x1000`–`0x1FFF` | Truyền thông (CiA 301) |
| `0x2000`–`0x5FFF` | Riêng nhà sản xuất |
| `0x6000`–`0x9FFF` | Device profile (CiA 401, 402, ...) |

| Index | Tên | Ghi chú |
|---|---|---|
| `0x1000` | Device type | Profile của thiết bị (ví dụ 402) |
| `0x1001` | Error register | Bit 0 lỗi chung; dòng, áp, nhiệt độ, truyền thông, profile, nhà sản xuất |
| `0x1003` | Pre-defined error field | Lịch sử lỗi |
| `0x1005` / `0x1006` | COB-ID SYNC / chu kỳ SYNC (µs) | |
| `0x1008`, `0x100A` | Tên, phiên bản phần mềm | Chuỗi |
| `0x1010` | Lưu tham số | Ghi `"save"` = `0x65766173` |
| `0x1011` | Khôi phục mặc định | Ghi `"load"` = `0x64616F6C` |
| `0x1014` | COB-ID EMCY | |
| `0x1016` / `0x1017` | Heartbeat consumer / producer (ms) | 0 = tắt |
| `0x1018` | Identity | 1 vendor-ID, 2 product, 3 revision, 4 serial |
| `0x1200` | SDO server parameter | |
| `0x1400+` / `0x1600+` | RPDO communication / mapping | |
| `0x1800+` / `0x1A00+` | TPDO communication / mapping | |
| `0x1F50`–`0x1F57` | Chương trình (CiA 302-3) | Mục 10 |

**EDS** mô tả OD của một *loại* thiết bị (tệp INI); **DCF** (Device Configuration File) là EDS đã điền giá trị cho một nút cụ thể. Sinh code OD từ EDS (hoặc cả hai từ một nguồn) để firmware và tài liệu không lệch nhau.

## 4. NMT, boot-up và heartbeat

![Trạng thái NMT](images/canopen-nmt.svg)

- Khung NMT: `000# <lệnh> <node-ID>`; node-ID `0` là quảng bá. Lệnh: `01` Start, `02` Stop, `80` Pre-operational, `81` Reset node, `82` Reset communication.
- **PDO chỉ chạy ở Operational**; SDO chạy ở Pre-operational và Operational; Stopped chỉ còn NMT và heartbeat.
- **Heartbeat** `0x700 + ID`, 1 byte: `0x04` Stopped, `0x05` Operational, `0x7F` Pre-operational. Byte `0x00` chỉ là khung **boot-up** một lần khi khởi động.
- **Consumer** đặt timeout ở `0x1016`; quá hạn thì báo lỗi (EMCY `0x8130`) và chuyển sang xử lý an toàn. Không dùng node guarding RTR (Remote Transmission Request) cho thiết kế mới.
- **Trình tự khởi động thường gặp:** boot-up → master đọc `0x1000`/`0x1018` → cấu hình bằng SDO → NMT Start → PDO chạy.

## 5. SDO: đọc ghi OD

Byte 0 là lệnh, byte 1–2 index (little-endian), byte 3 subindex, byte 4–7 dữ liệu. Client gửi `0x600 + ID`, server đáp `0x580 + ID`.

| Thao tác | Hỏi | Đáp |
|---|---|---|
| Đọc | `40 idx idx sub 00 00 00 00` | `43`/`47`/`4B`/`4F`: 4/3/2/1 byte hợp lệ, hoặc `41` (segmented, có kích thước) |
| Ghi 4/3/2/1 byte | `23` / `27` / `2B` / `2F` | `60 idx idx sub 00 00 00 00` |
| Hủy | `80 idx idx sub <mã>` | (cả hai chiều) |

**Ví dụ.** Đọc vendor-ID của node 5: `0x605: 40 18 10 01 00 00 00 00`; đáp `0x585: 43 18 10 01 <4 byte>`. Đặt heartbeat 500 ms (`0x01F4`): `0x605: 2B 17 10 00 F4 01 00 00`; đáp `0x585: 60 17 10 00 00 00 00 00`.

| Kiểu | Khi dùng | Khung | Hiệu dụng ở 500 kbit/s |
|---|---|---|---|
| Expedited | ≤ 4 byte | 2 | |
| Segmented | Dài hơn | Khởi đầu (`21`), rồi mỗi đoạn 7 byte, toggle bit đổi mỗi đoạn, mỗi đoạn có xác nhận (`20`/`30`) | ≈ 15,8 kB/s |
| Block | Khối lớn, firmware | Một ACK (Acknowledge) cho cả block | ≈ 31,3 kB/s |

![SDO block download](images/canopen-sdo-block.svg)

- **Block:** khởi đầu `C6` (có CRC, có kích thước); server đáp `A4` kèm `blksize` (1–127). Đoạn: byte 0 = `seqno` (bit 7 = đoạn cuối) + 7 byte dữ liệu. ACK `A2 ackseq blksize`. Kết thúc `C1 | n<<2` (n = số byte đệm của đoạn cuối) + CRC-16; đáp `A1`.
- **CRC-16 của block:** poly `0x1021`, giá trị đầu 0, không đảo bit (XMODEM); `crc("123456789") = 0x31C3`.
- **Chọn `blksize`:** RAM bằng `blksize × 7` byte. Khi bus sạch càng lớn càng nhanh; khi mất đoạn, mất cả phần còn lại của block. Mô phỏng 64 KiB (kibibyte) ở 500 kbit/s, rơi 5% đoạn: `blksize` 127 mất 14,0 s, 32 mất 4,6 s, 16 mất 3,3 s (sạch: 2,1 s).
- Server phải **luôn trả abort đúng mã**, không im lặng, và không để một lệnh sai làm hỏng trạng thái SDO.

| Mã abort | Nghĩa | Mã abort | Nghĩa |
|---|---|---|---|
| `0x05030000` | Toggle bit không đổi | `0x06020000` | Không có đối tượng |
| `0x05040000` | SDO quá hạn | `0x06040041` / `42` | Không ánh xạ được / vượt chiều dài PDO |
| `0x05040001` | Lệnh không hợp lệ | `0x06070010` | Sai kiểu hoặc độ dài |
| `0x05040002` / `03` | Sai blksize / seqno | `0x06090011` | Không có subindex |
| `0x05040004` | Sai CRC | `0x06090030` | Giá trị ngoài dải |
| `0x06010001` / `02` | Đọc WO (Write-Only) / ghi RO (Read-Only) | `0x08000022` | Sai trạng thái thiết bị |

## 6. PDO: dữ liệu thời gian thực

PDO là khung 1–8 byte **không có giao thức**: ý nghĩa nằm hết ở cấu hình, không ACK.

**Tham số truyền thông** (`0x1400+n` RPDO, `0x1800+n` TPDO): sub 1 COB-ID (bit 31 = 1 là *tắt*), sub 2 transmission type, sub 3 inhibit time (bội của 100 µs), sub 5 event timer (ms), sub 6 SYNC start.

**Mapping** (`0x1600+n`, `0x1A00+n`): sub 0 = số mục; mỗi mục 32 bit = `index<<16 | sub<<8 | độ dài bit`. Ví dụ `0x60410010` = statusword (`0x6041:0`, 16 bit).

| Transmission type | TPDO được gửi khi |
|---|---|
| `0` | Ở SYNC kế tiếp, nếu dữ liệu đã đổi |
| `1`–`240` | Mỗi N SYNC |
| `254`, `255` | Theo sự kiện (đổi dữ liệu hoặc hết event timer) |

**Đổi mapping an toàn** (ở Pre-operational): (1) COB-ID bit 31 = 1 → (2) mapping sub 0 = 0 → (3) ghi các mục → (4) sub 0 = số mục → (5) COB-ID bit 31 = 0. Server từ chối nếu sai điều kiện hoặc tổng quá 8 byte (`0x06040042`).

PDO đồng bộ cho **thời điểm lấy mẫu/áp dụng chung** trên mọi nút. Mất khung PDO được che bởi CAN; nút ngừng gửi chỉ phát hiện qua heartbeat, event timer ở bên nhận, hoặc bộ đếm trong dữ liệu.

### Tải bus

Khung `n` byte ≈ `47 + 8n` bit (danh định); 8 byte = 111 bit, xấu nhất ≈ 135 bit. Chu kỳ gồm 1 SYNC (47 bit) và, cho `N` nút, `N` RPDO + `N` TPDO:

`bit = 47 + 2·N·111`, `tải = bit / (tốc độ × chu kỳ)`

![Tải bus theo chu kỳ SYNC](images/canopen-busload.svg)

| 8 nút, PDO 8 byte hai chiều (1823 bit) | 1 Mbit/s | 500 kbit/s |
|---|---|---|
| SYNC 1 ms | **182%** (không khả thi) | 365% |
| SYNC 2 ms | 91% | 182% |
| SYNC 5 ms | **36,5%** | 73% |

Heartbeat 100 ms của 8 nút chỉ `8 × 55 bit / 0,1 s = 4,4 kbit/s` (0,44% ở 1 Mbit/s). Chữa khi quá tải, theo thứ tự: giảm payload, chia bus, tăng chu kỳ, gửi theo sự kiện, CAN FD (CAN with Flexible Data-rate). Mục tiêu thiết kế < 50% (tính cả bit-stuffing xấu nhất khi kiểm hạn chót).

## 7. SYNC, EMCY, TIME

- **SYNC** `0x080`, thường không dữ liệu; chu kỳ ở `0x1006` của nút phát.
- **EMCY** `0x080 + ID`, 8 byte: `[mã lỗi (2 byte LE), error register (1), 5 byte riêng]`. Mã `0x0000` = hết lỗi.

| Nhóm mã EMCY | Nghĩa | Nhóm mã EMCY | Nghĩa |
|---|---|---|---|
| `0x1000` | Lỗi chung | `0x8110` | Tràn bộ nhận CAN |
| `0x2000` / `0x3000` | Dòng / áp | `0x8120` | Error passive |
| `0x4000` | Nhiệt độ | `0x8130` | Mất heartbeat/guard |
| `0x5000` / `0x6000` | Phần cứng / phần mềm | `0x8140` | Phục hồi sau bus-off |
| `0x8100` | Truyền thông | `0xFF00` | Riêng thiết bị |

## 8. Node-ID và LSS

Node-ID đặt bằng DIP (Dual In-line Package) switch, chân cấu hình, flash, hoặc **LSS** (CiA 305): nút chưa cấu hình có node-ID `255` chờ master gán qua `0x7E5` (đáp `0x7E4`); chọn nút bằng bộ bốn `0x1018` hoặc **Fast Scan** khi chưa biết nút nào có mặt. Lắp thêm nút cùng loại không cần DIP switch.

## 9. Device profile: CiA 402 tối thiểu

Driver, servo, biến tần. Đối tượng chính: controlword `0x6040`, statusword `0x6041`, chế độ `0x6060`, vận tốc đặt `0x60FF`, vị trí thực `0x6064`. Chế độ: 1 profile position, 3 profile velocity, 6 homing, 8 CSP (Cyclic Synchronous Position), 9 CSV (Cyclic Synchronous Velocity), 10 CST (Cyclic Synchronous Torque).

| Muốn | Controlword | Trạng thái đạt được (statusword & `0x6F`) |
|---|---|---|
| Shutdown | `0x06` | Ready to switch on: `0x21` |
| Switch on | `0x07` | Switched on: `0x23` |
| Enable operation | `0x0F` | Operation enabled: `0x27` |
| Disable voltage | `0x00` | Switch on disabled: `0x40` |
| Fault reset | `0x80` (cạnh lên) | Thoát Fault |

Đi theo thứ tự `06 → 07 → 0F` và **chờ statusword đúng** trước khi gửi lệnh kế. Dừng khẩn cấp không được dựa vào PDO thường (CANopen Safety, CiA 304, hoặc mạch phần cứng độc lập).

## 10. Update firmware qua CANopen (CiA 302-3)

| Index | Dùng để |
|---|---|
| `0x1F50:n` | Ghi ảnh firmware (DOMAIN, qua SDO block) |
| `0x1F51:n` | Điều khiển: `0` stop, `1` start, `2` reset, `3` clear (xóa vùng đích) |
| `0x1F56:n` | Định danh phần mềm đã nạp |
| `0x1F57:n` | Trạng thái flash (bit 0 đang lập trình, bit cao là mã lỗi) |

Trình tự: đọc `0x1018` (đúng thiết bị?) → `0x1F51:1 = 0` → nút vào bootloader, gửi boot-up → `0x1F51:1 = 3` (xóa, có thể vài giây: đặt timeout SDO đủ lớn) → SDO block vào `0x1F50:1` → đọc `0x1F56`, `0x1F57` → `0x1F51:1 = 1`. Bootloader ghi flash sau khi nhận đủ block rồi mới ACK, và phải xác thực CRC32, version, chữ ký. Chi tiết và số liệu: Module 19, Mục 3.7. SDO không xác thực: bảo vệ bằng chữ ký ảnh.

Thời gian ở 500 kbit/s, chưa tính xóa/ghi: 64 KiB mất 4,16 s (segmented) hoặc 2,10 s (block); 16 nút × 128 KiB tuần tự ≈ 67 s.

## 11. Công cụ

| Việc | Công cụ |
|---|---|
| Soạn OD, sinh EDS và code | CANopenEditor, công cụ của hãng stack |
| Stack | CANopenNode (C, có cổng STM32) hoặc thương mại |
| Master trên PC (Personal Computer) | `python-canopen`: `canopen.Network()`, `network.add_node(id, eds)`, `node.sdo[...]`, `node.sdo.open(index, sub, "wb", size=n, block_transfer=True)` |
| Bắt khung | `candump`, `cansend` (SocketCAN); `python-can` có bus `virtual` không cần phần cứng |
| Đo | Analyzer giải mã CAN, oscilloscope vi sai, ohm kế (60 Ω khi tắt nguồn) |

```python
import canopen
net = canopen.Network()
net.connect(interface="virtual", channel="lab")      # hoặc socketcan, pcan
node = net.add_node(5, "device.eds")
node.sdo[0x1017].raw = 500                           # heartbeat 500 ms
node.nmt.state = "OPERATIONAL"
```

Tên tham số có thể đổi giữa các bản `python-canopen`; đối chiếu bản bạn cài.

## 12. Lỗi hay gặp

- **Hai nút cùng node-ID.** Lỗi bit/CRC hàng loạt; chỉ phát hiện bằng cấu hình và analyzer.
- **EDS lệch OD của firmware.** Master cấu hình sai mà không báo lỗi; sinh cả hai từ một nguồn.
- **Cấu hình PDO khi PDO còn hợp lệ.** Khung gửi ra với mapping nửa cũ nửa mới; tắt PDO (bit 31) trước khi đổi.
- **Không tính tải bus.** 8 trục 1 kHz với PDO 8 byte hai chiều không vừa 1 Mbit/s (182%).
- **Timeout SDO ngắn cho lệnh xóa flash.** Lệnh `0x1F51:1 = 3` mất vài giây; timeout theo từng loại lệnh.
- **Xử lý SDO trong ISR (Interrupt Service Routine), hoặc giữ khóa OD khi ghi flash.** ISR chỉ nhận khung; không khóa OD trong lúc chặn CPU (Central Processing Unit).
- **Quên NMT Start.** Nút ở Pre-operational im lặng về PDO dù cấu hình đúng.
- **Không có hành động khi mất heartbeat.** Đầu ra giữ giá trị cuối; xác định trước và thử bằng cách rút cáp.
- **Ghi `0x1F50` khi ứng dụng đang chạy.** Chỉ chấp nhận ở bootloader; trả `0x08000022` ở chế độ khác.
- **Coi CANopen là bảo mật.** SDO, NMT không xác thực; ai trên bus cũng dừng/khởi động được nút.

## Nguồn

**Đã đối chiếu bằng cách chạy mã hoặc kiểm công cụ** (tháng 12/2026):

1. `tools/canopen_sdo_sim.py` của giáo trình Embedded: mã hóa SDO expedited/segmented/block, CRC-16 (`0x31C3`), bảng thời gian và `blksize` (mục 5, 10). Số liệu mô phỏng, chưa đo trên bus thật.
2. `python-canopen` 2.4.1: chữ ký `SdoClient.open(..., block_transfer=...)`, `Network.connect`, `add_node` đã kiểm bằng cài đặt (mục 11): <https://github.com/christiansandberg/canopen>.
3. Cài đặt tham chiếu `canopen_program.c` trong Zephyr (đối tượng `0x1F50`, `0x1F51`, `0x1F56`, `0x1F57` và giá trị `0`–`3` của `0x1F51`): <https://github.com/zephyrproject-rtos/zephyr/tree/main/modules/canopennode> (mục 10, qua trích đoạn tìm kiếm).
4. Tài liệu CANopenNode: <https://canopennode.github.io/CANopenNode/group__CO__CANopen.html> (hàm khởi tạo và vòng chạy).

**Tài liệu gốc để tra thêm, chưa mở được nội dung** nên đừng coi là đã đối chiếu: CiA 301 (lớp ứng dụng; lần thử tải bản v4.0.2 bị lỗi 502/429), CiA 302-3, CiA 305, CiA 402, CiA 304, CiA 1301, EN 50325-4/-5. Các byte lệnh SDO, mã abort, mã EMCY, chữ ký `0x1010`/`0x1011`, transmission type, trình tự đổi mapping và tên bit của statusword CiA 402 trong tài liệu này viết từ hiểu biết về chuẩn và đã được kiểm nhất quán với bộ mô phỏng, nhưng **chưa so với văn bản CiA**; kiểm lại trước khi dùng cho sản phẩm. Bit của `0x1F57` đặc biệt cần đối chiếu.
