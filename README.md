# Chiếc đèn trên đồi chè · Whimsical Storybook Style & Motion Kit

**Bộ skill minh họa sách thiếu nhi + kit dựng chuyển động 2.5D (10 giây · 1280×720 · 24 fps · H.264 · không âm thanh).** Hai cảnh nguyên bản lấy nhịp wide → close và chất liệu gouache/watercolor/chì màu từ clip tham chiếu, không dùng hình/nhạc của clip trong video xuất.

- **00:00–00:05:** thung lũng (`W01`), sương (`W02`) và lá tiền cảnh (`W03`) là ba lớp tách rời trên nền đã được điền sạch vùng khuất dưới chân đồi. Camera tiến nhẹ, sương trôi phải, lá gần trôi trái và phóng đại theo phối cảnh gần-xa (`plant_zoom_power: 1.8`).
- **00:05–00:10:** nền dưới mái hiên (`C01`) đã được điền phần khuất, đèn (`C02`) là PNG tách rời có lỗ alpha thật ở vòng treo và hai tay đèn xoay quanh móc; nét gió (`C03`) là lớp riêng mờ dần.

## Cấu trúc & tự động nhận diện skill

- `.agents/skills.json`: khai báo auto-discovery trong Antigravity để workspace tự động nạp skill `whimsical-storybook-style` ở thư mục gốc mà vẫn giữ nguyên cấu trúc thư mục portable.
- `whimsical-storybook-style/`: thư mục skill chính thức, gồm [SKILL.md](whimsical-storybook-style/SKILL.md), tài liệu tham chiếu ([video-opening.md](whimsical-storybook-style/references/video-opening.md), [motion-production.md](whimsical-storybook-style/references/motion-production.md), [eval-rubric.md](whimsical-storybook-style/references/eval-rubric.md)), bộ fixture 6 ca / 9 lượt ([suite.json](whimsical-storybook-style/references/suite.json)) và script chấm điểm chuẩn thư viện chuẩn Python ([evaluate.py](whimsical-storybook-style/scripts/evaluate.py)).
- `layers/`: 6 file theo thứ tự ghi trong [layout.json](layout.json): hai JPEG nền đã dọn sạch vật thể động (`W01-thung-lung.jpg`, `C01-nen-khong-den.jpg`) và bốn PNG alpha (`W02-suong.png`, `W03-la-tien-canh.png`, `C02-den-long.png`, `C03-net-gio.png`). Có thể import vào CapCut/Resolve theo thứ tự nền → hiệu ứng → tiền cảnh/nhân vật như JSON.
- `layout.json`: thông số khung, layer order, camera, tốc độ, hệ số zoom theo chiều sâu (`mist_zoom_power`, `plant_zoom_power`) và điểm neo (`peg_normalized`, `ring_pivot_normalized`). `W03-la-tien-canh.png` giữ nguyên tỷ lệ gốc `3.34:1` (`1450×434`, không ép bẹt).
- `render.py`: dựng khung bằng Pillow + NumPy dùng chế độ premultiplied **`RGBa`** và phép biến đổi `AFFINE` một bước dưới mức 1 pixel (`subpixel`), loại bỏ hoàn toàn bước nhảy 1 px và viền tối khi xoay/thu phóng trên nền trong suốt.
- `verify.py`: kiểm định file MP4 thực tế bằng `ffprobe`/`ffmpeg` (codec, kích thước, 240 khung, điểm cắt tại giây 5,00, lỗ alpha tương đối trên hai tay đèn & vòng treo, kiểm tra không méo tỷ lệ `W03`, kiểm tra viền trên khung hình giải mã trực tiếp từ MP4).
- `tests/test_kit.py`: bộ kiểm thử tự động `unittest` kiểm tra discovery manifest, link tương đối, tái lập điểm eval, chống dark-halo premultiplied, độ mượt subpixel, CLI `--frame` và xuất MP4 end-to-end.
- `review/`: ảnh tiếp xúc giải mã từ MP4 ([Khung-hinh-sau-xuat.jpg](review/Khung-hinh-sau-xuat.jpg)), báo cáo eval ([Eval-report.md](review/Eval-report.md)), ảnh đối chiếu 9 ca ([Eval-contact-sheet.jpg](review/Eval-contact-sheet.jpg)), dữ liệu gốc & điểm chấm ([general-still-observations.json](review/general-still-observations.json), [General-still-metrics.json](review/General-still-metrics.json)), prompt tách lớp ([prompts-motion.json](review/prompts-motion.json)) và kết quả nghiệm thu ([verification.json](review/verification.json)).

## Cài đặt & chạy kiểm thử

Cài Python 3.10+, thư viện trong `requirements.txt`, và `ffmpeg`/`ffprobe` có trong `PATH`:
```sh
python3 -m pip install -r requirements.txt
python3 render.py --out Chiec-den-tren-doi-che.mp4
python3 verify.py Chiec-den-tren-doi-che.mp4
```
Xem nhanh một khung:
```sh
python3 render.py --frame 6.7 --out frame.png
```
Kiểm tra bộ eval & bộ test tự động:
```sh
python3 whimsical-storybook-style/scripts/evaluate.py verify
python3 whimsical-storybook-style/scripts/evaluate.py score review/general-still-observations.json
python3 -m unittest discover -s tests -v
```

## Nghiệm thu End-to-End & Evals

### 1. Video 2.5D (`review/verification.json`)
- Giải mã **đủ 240/240 khung** H.264 1280×720 @ 24 fps, không có khung trùng lặp liền kề (`239/239` bước dịch chuyển > 0,005), một cú cắt duy nhất sau khung `119` tại `5,00s` (`hard_cut_gray_delta: 53.28`, `p95_in_shot_gray_delta: 0.67`).
- Kiểm tra không hở mép đen ở 9 mốc thời gian giải mã trực tiếp từ file MP4 (`decoded_edge_smoke_test_passed: true`) và kiểm tra tỷ lệ gốc lớp tiền cảnh (`aspect_distortion_checked: true`).
- Lỗ vòng treo và **cả hai khe tay đèn** trên `C02-den-long.png` đều có alpha `0` thực; ẩn lớp tiền cảnh `W03` thay đổi `15,65%` khung hình (lộ sạch nền đồi `W01`), ẩn lớp đèn `C02` thay đổi `7,82%` khung hình (lộ sạch nền `C01`).
- Dịch chuyển tiền cảnh −56,0 px, sương +60,5 px; góc lắc đèn từ −4,58° đến +5,04°.

### 2. Đánh giá Skill tạo ảnh (`review/Eval-report.md`)
- **Đối chứng có cặp (`TC1–TC3`, 1 lượt sinh đầu mỗi ảnh, không retry):**
  - Baseline (`control`): **25/36** (`0/3` đạt ngưỡng), liên tục vướng viền mực pen-and-ink (`lineless=0`), ngả vàng nâu đơn sắc (`TC2`) hoặc sai tỷ lệ/thêm biển hiệu (`TC3`).
  - Skill sau hiệu chỉnh (Round 2): **36/36 (+11 điểm, `3/3` đạt chuẩn E2E 12/12)**, đường nét thuần gouache không viền đen, tách lớp tiền/trung/hậu rõ ràng, không khung trắng viền ngoài.
- **Holdout (`H1`, `H2`, `V1`):** **33/36** (`H2` Round 2 đạt `12/12`; `H1` đạt `11/12` và `V1` đạt `10/12` từ lượt Round 1 — chưa thể sinh lại trong Round 2 do giới hạn quota tạm thời của model ảnh, được ghi chú minh bạch trong [Eval-report.md](review/Eval-report.md)). Toàn bộ `9/9` ảnh giữ đúng tỷ lệ gốc `16:9` / `4:3` / `9:16` với sai số `0,00%`.
