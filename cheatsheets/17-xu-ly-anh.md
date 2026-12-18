# 17. Xử lý ảnh cổ điển

> **Dùng nhiều ở:** Computer Vision ([2.1](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/02-image-processing/lessons/2.1-image-fundamentals.md), [2.2](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/02-image-processing/lessons/2.2-spatial-filtering.md), [2.4](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/02-image-processing/lessons/2.4-morphology.md), [2.5](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/02-image-processing/lessons/2.5-segmentation-va-feature-extraction-truyen-thong.md), [2.6](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/02-image-processing/lessons/2.6-image-quality.md), [5.6](https://github.com/namlp198/computer-vision-master-curriculum/blob/main/05-2d-perception/lessons/5.6-industrial-vision.md)), SLAM & Nav2 ([2.3](https://github.com/namlp198/slam-nav2-master-curriculum/blob/main/02-lidar-visual-lio/lessons/2.3-visual-slam.md), đặc trưng ảnh).
>
> **Đọc trước:** [06. Tích chập, Fourier, chống chồng phổ](06-xu-ly-tin-hieu-so.md), [01. Đại số tuyến tính (trị riêng)](01-dai-so-tuyen-tinh.md), [08. Camera và homography](08-hinh-hoc-3d.md).
>
> **Quy ước:** ảnh là mảng $I[y, x]$ (hàng trước, cột sau), gốc ở góc trên trái, y hướng xuống.

## 1. Ảnh số

| Nội dung | Ghi nhớ |
|---|---|
| Xám từ màu (BT.601, OpenCV (Open Source Computer Vision Library) dùng) | $Y = 0{,}299R + 0{,}587G + 0{,}114B$ |
| Xám từ màu (BT.709, HDTV (High-Definition Television), sRGB) | $Y = 0{,}2126R + 0{,}7152G + 0{,}0722B$ |
| Thứ tự kênh | OpenCV đọc ảnh theo **BGR** (Blue-Green-Red); Matplotlib, PIL (Python Imaging Library), PyTorch theo RGB (Red-Green-Blue) |
| HSV (Hue–Saturation–Value) | Tách màu (H) khỏi độ sáng (V); OpenCV 8 bit để H trong 0–179 |
| sRGB | Mã hóa gamma ≈ 2,2; trộn, làm mờ, đổi kích thước đúng nhất trong không gian tuyến tính |
| Dung lượng | 1920 × 1080 × 3 byte ≈ 6,2 MB (megabyte) mỗi khung; 30 fps là 187 MB/s chưa nén |

## 2. Phép toán điểm và phân ngưỡng

| Phép toán | Công thức |
|---|---|
| Kéo giãn tương phản | $s = (r - r_{min}) \dfrac{L - 1}{r_{max} - r_{min}}$ |
| Gamma | $s = (L - 1)\left(\dfrac{r}{L - 1}\right)^{\gamma}$; $\gamma < 1$ làm sáng vùng tối |
| Cân bằng histogram | $s_k = (L - 1)\,\mathrm{CDF}(r_k)$ |
| CLAHE (Contrast Limited Adaptive Histogram Equalization) | Cân bằng theo từng ô, cắt histogram ở ngưỡng clip để không khuếch đại nhiễu |
| Ngưỡng thích nghi | So với trung bình hoặc Gauss cục bộ trừ hằng số $C$: chịu được ánh sáng không đều |

**Otsu** chọn ngưỡng $t$ cực đại hóa phương sai giữa hai lớp:

$$
\sigma_B^2(t) = \omega_0(t)\,\omega_1(t)\,\left[\mu_0(t) - \mu_1(t)\right]^2
$$

![Histogram hai đỉnh và ngưỡng Otsu](images/ip-otsu.svg)

*Histogram mô phỏng từ hai phân phối Gauss. Otsu hoạt động tốt khi histogram có hai đỉnh rõ; một lớp quá nhỏ hoặc ánh sáng không đều thì dùng ngưỡng thích nghi.*

## 3. Lọc không gian

| Bộ lọc | Kernel hoặc công thức | Dùng khi |
|---|---|---|
| Trung bình (box) | $\frac{1}{k^2}\mathbf{1}_{k \times k}$ | Nhanh; ảnh tích phân cho chi phí $O(1)$ mỗi pixel |
| Gauss | $G_\sigma(x, y) \propto e^{-(x^2 + y^2)/2\sigma^2}$, kích thước $2\lceil 3\sigma\rceil + 1$ | Khử nhiễu Gauss; tách được |
| Trung vị | Giá trị giữa của cửa sổ | Nhiễu muối tiêu; giữ cạnh |
| Song phương (bilateral) | Trọng số theo khoảng cách ($\sigma_s$) và chênh lệch cường độ ($\sigma_r$) | Làm mịn mà giữ cạnh; chậm |
| Sobel | $G_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix}$, $G_y = G_x^T$ | Đạo hàm bậc nhất có làm mịn |
| Laplace | $\begin{bmatrix} 0 & 1 & 0 \\ 1 & -4 & 1 \\ 0 & 1 & 0 \end{bmatrix}$ | Đạo hàm bậc hai; rất nhạy nhiễu, thường dùng sau Gauss LoG (Laplacian of Gaussian) |
| Làm nét (unsharp mask) | $I + \alpha(I - G_\sigma * I)$ | Tăng độ nét cảm nhận |

- Độ lớn gradient $\sqrt{G_x^2 + G_y^2}$, hướng $\mathrm{atan2}(G_y, G_x)$, vuông góc với cạnh.
- DoG (Difference of Gaussians) (hiệu hai Gauss với tỉ lệ σ khoảng 1,6) xấp xỉ LoG; đây là nền của SIFT (Scale-Invariant Feature Transform).
- Biên ảnh: phản xạ (`BORDER_REFLECT_101`, mặc định OpenCV) ít tạo cạnh giả hơn đệm 0.

![Đạo hàm của tín hiệu có nhiễu, trước và sau khi làm mịn Gauss](images/ip-edge.svg)

*Đạo hàm khuếch đại nhiễu; làm mịn Gauss trước (hoặc đạo hàm của Gauss) mới thấy rõ vị trí cạnh.*

## 4. Cạnh, góc và đặc trưng

**Canny:** làm mịn Gauss → gradient → triệt tiêu điểm không cực đại theo hướng gradient NMS (Non-Maximum Suppression) → ngưỡng trễ với cao : thấp khoảng 2 : 1 đến 3 : 1, giữ cạnh yếu chỉ khi nối với cạnh mạnh.

**Harris và Shi–Tomasi.** Ma trận cấu trúc trong cửa sổ $w$:

$$
M = \sum_{x, y} w \begin{bmatrix} I_x^2 & I_x I_y \\ I_x I_y & I_y^2 \end{bmatrix}, \qquad R = \det M - k\,(\mathrm{tr}\,M)^2,\ k = 0{,}04\text{–}0{,}06
$$

| $\lambda_1, \lambda_2$ của $M$ | Vùng |
|---|---|
| Cả hai nhỏ | Phẳng |
| Một lớn, một nhỏ | Cạnh: chỉ định vị được theo một hướng (bài toán khẩu độ) |
| Cả hai lớn | Góc: định vị được; Shi–Tomasi dùng $\min(\lambda_1, \lambda_2)$ |

| Đặc trưng | Mô tả | So khớp | Ghi chú |
|---|---|---|---|
| SIFT | 128 số thực, bất biến tỉ lệ và xoay | L2 | Chính xác, chậm hơn |
| ORB (Oriented FAST and Rotated BRIEF) | FAST + BRIEF (Binary Robust Independent Elementary Features) có hướng, 256 bit | Hamming | Rất nhanh; dùng trong ORB-SLAM |
| AKAZE (Accelerated-KAZE) | Không gian tỉ lệ phi tuyến, nhị phân | Hamming | Giữ cạnh tốt hơn |

- **Ratio test (Lowe):** giữ cặp khi khoảng cách tốt nhất < 0,7–0,8 lần khoảng cách tốt nhì. Sau đó lọc bằng RANSAC (RANdom SAmple Consensus) với mô hình hình học (homography, ma trận cơ bản).
- **Hough đường thẳng:** $\rho = x\cos\theta + y\sin\theta$; mỗi điểm cạnh bỏ phiếu cho một đường sin trong không gian $(\rho, \theta)$.

## 5. Hình thái học và vùng liên thông

![Co, giãn, mở, đóng trên ảnh nhị phân](images/ip-morphology.svg)

*Phần tử cấu trúc 3 × 3. Mở xóa đốm nhỏ và gai; đóng lấp lỗ và khe hẹp.*

| Phép toán | Định nghĩa | Tác dụng |
|---|---|---|
| Co (erosion) | $A \ominus B$: giữ pixel khi $B$ nằm gọn trong $A$ | Mỏng vật, xóa đốm |
| Giãn (dilation) | $A \oplus B$ | Dày vật, nối khe |
| Mở (opening) | $(A \ominus B) \oplus B$ | Xóa đốm sáng nhỏ hơn $B$, giữ kích thước vật lớn |
| Đóng (closing) | $(A \oplus B) \ominus B$ | Lấp lỗ tối nhỏ hơn $B$ |
| Gradient hình thái | $(A \oplus B) - (A \ominus B)$ | Đường viền |
| Top-hat | $A - (A \circ B)$ | Chi tiết sáng nhỏ trên nền không đều |

Vùng liên thông: kề 4 hoặc kề 8 cho kết quả khác nhau ở các pixel chéo; dùng nhất quán giữa vật và nền. Mỗi vùng cho diện tích, khung bao, trọng tâm từ moment $m_{10}/m_{00}$, $m_{01}/m_{00}$.

## 6. Biến đổi hình học và đa tỉ lệ

| Biến đổi | Bậc tự do | Giữ nguyên |
|---|---|---|
| Tịnh tiến | 2 | Mọi thứ trừ vị trí |
| Euclid (xoay + tịnh tiến) | 3 | Độ dài, góc |
| Đồng dạng | 4 | Góc, tỉ lệ độ dài |
| Affine | 6 | Đường song song, tỉ lệ trên một đường |
| Homography | 8 | Đường thẳng |

- **Ánh xạ ngược:** với mỗi pixel đích, tính vị trí nguồn rồi nội suy. Ánh xạ xuôi để lại lỗ.
- **Nội suy:** gần nhất (cho nhãn, mặt nạ), song tuyến (mặc định), song lập phương (đẹp hơn, có thể vọt lố). Thu nhỏ dùng `INTER_AREA` hoặc làm mờ trước để tránh chồng phổ.
- **Kim tự tháp ảnh:** mỗi tầng giảm một nửa mỗi chiều; tổng số pixel của mọi tầng không quá 4/3 ảnh gốc.

## 7. Chất lượng ảnh

| Chỉ số | Công thức | Ghi chú |
|---|---|---|
| PSNR (Peak Signal-to-Noise Ratio) | $10\log_{10}\dfrac{\mathrm{MAX}^2}{\mathrm{MSE}}$ | 8 bit: 30 dB ứng với RMSE (Root Mean Square Error) ≈ 8 mức xám; 40 dB ≈ 2,6 |
| SSIM (Structural Similarity Index Measure) | So sánh độ sáng, tương phản, cấu trúc cục bộ; tối đa 1 | Gần cảm nhận của người hơn PSNR |
| Độ nét | Phương sai của ảnh Laplace | So sánh tương đối trên cùng cảnh; dùng để lấy nét tự động |
| SNR (Signal-to-Noise Ratio) do nhiễu photon | $\sqrt{N}$ với $N$ electron thu được | 10000 e⁻ cho SNR 100 (40 dB) |

## 8. Lỗi hay gặp

- **Lẫn BGR và RGB.** Màu sai, mô hình học sâu giảm độ chính xác mà không báo lỗi.
- **Tràn số `uint8`.** NumPy (Numerical Python) quay vòng (250 + 10 = 4), OpenCV bão hòa (255); đổi sang `int16` hoặc `float32` trước khi cộng trừ.
- **Nhầm (x, y) với (hàng, cột).** `img[y, x]` trong NumPy, nhưng `cv2.circle(img, (x, y), …)`.
- **Thu nhỏ ảnh không lọc trước.** Chồng phổ tạo vân moiré và cạnh răng cưa.
- **Lấy đạo hàm khi chưa làm mịn.** Nhiễu lấn át cạnh; dùng Sobel, Scharr hoặc đạo hàm của Gauss.
- **Ngưỡng cố định dưới ánh sáng thay đổi.** Dùng Otsu, ngưỡng thích nghi, hoặc kiểm soát chiếu sáng (thường là cách rẻ nhất trong thị giác công nghiệp).
- **Phân ngưỡng ảnh JPEG (Joint Photographic Experts Group).** Nhiễu khối 8 × 8 tạo đường biên giả; lấy ảnh không nén khi cần đo chính xác.

## Nguồn

1. R. C. Gonzalez, R. E. Woods, *Digital Image Processing*, 4th ed., Pearson, 2018. Mục 2, 3, 5.
2. R. Szeliski, *Computer Vision: Algorithms and Applications*, 2nd ed., Springer, 2022: <https://szeliski.org/Book/>. Mục 3, 4, 6.
3. N. Otsu, "A Threshold Selection Method from Gray-Level Histograms", *IEEE Transactions on Systems, Man, and Cybernetics*, 1979: <https://doi.org/10.1109/TSMC.1979.4310076>.
4. J. Canny, "A Computational Approach to Edge Detection", *IEEE TPAMI*, 1986: <https://doi.org/10.1109/TPAMI.1986.4767851>.
5. C. Harris, M. Stephens, "A Combined Corner and Edge Detector", *Alvey Vision Conference*, 1988; J. Shi, C. Tomasi, "Good Features to Track", *CVPR*, 1994.
6. D. G. Lowe, "Distinctive Image Features from Scale-Invariant Keypoints", *IJCV*, 2004: <https://doi.org/10.1023/B:VISI.0000029664.99615.94>; E. Rublee và cộng sự, "ORB: An Efficient Alternative to SIFT or SURF", *ICCV*, 2011.
7. Z. Wang và cộng sự, "Image Quality Assessment: From Error Visibility to Structural Similarity", *IEEE TIP*, 2004: <https://doi.org/10.1109/TIP.2003.819861>. SSIM.
8. ITU-R, *Recommendation BT.601* và *BT.709*: <https://www.itu.int/rec/R-REC-BT.709>. Hệ số độ sáng.
9. OpenCV documentation, *Image Processing (imgproc)*: <https://docs.opencv.org/4.x/d7/dbd/group__imgproc.html>.
