# Chiếc đèn trên đồi chè · Storybook motion kit

**Video 10 giây · 1280×720 · 24 fps · H.264 · không âm thanh.** Hai cảnh nguyên bản lấy nhịp wide → close và chất liệu tranh từ clip cậu gửi, không dùng hình/nhạc của clip trong video xuất. Video MP4 gửi riêng.

- **00:00–00:05:** thung lũng, sương và lá là ba lớp. Camera tiến nhẹ, sương trôi phải và lá gần trôi trái.
- **00:05–00:10:** nền dưới mái hiên đã được điền phần khuất, đèn là PNG tách rời xoay quanh móc; nét gió là lớp riêng mờ dần. Không còn một đèn tĩnh nằm sẵn trong nền.

## Dùng lại hoặc sửa

- `whimsical-storybook-style/`: thư mục skill, gồm preset ảnh tĩnh và hướng dẫn tách lớp/dựng video. ZIP không tự cài vào tài khoản nào.
- `layers/`: sáu file theo thứ tự ghi trong `layout.json`: hai JPEG nền và bốn PNG alpha. Có thể import vào CapCut/Resolve theo thứ tự nền → hiệu ứng → tiền cảnh/nhân vật như JSON. Đây là ảnh rời và thông số dựng, không phải file project CapCut. Tắt riêng lớp đèn hoặc lá để xem nền bên dưới.
- `layout.json`: thông số khung, layer order, camera, tốc độ và điểm neo. Mỗi tọa độ tuyệt đối dùng pixel trên canvas 1280×720; trục x sang phải, y xuống; `peg_normalized` là điểm móc trong ảnh nền trước khi camera dịch, `ring_pivot_normalized` là điểm xoay đo theo ảnh đèn đã cắt gọn. `camera_from/to` = zoom, x, y. Thời gian dùng giây. Đổi kích thước thì đổi tương ứng các giá trị pixel.
- `render.py` dựng khung bằng Pillow và mã hóa FFmpeg; `verify.py` kiểm file MP4 và các lớp; `review/` chứa hình trích từ MP4 đã xuất, prompt, kết quả kiểm và điểm style ảnh tĩnh riêng.

Cài Python 3, Pillow, NumPy, và FFmpeg/FFprobe có trong PATH; chạy từ thư mục giải nén:
```sh
python -m pip install Pillow numpy
python render.py --out Chiec-den-tren-doi-che.mp4
python verify.py Chiec-den-tren-doi-che.mp4
```
Xem một khung nhanh: `python render.py --frame 6.7 --out frame.png`.

## Nghiệm thu

Đã giải mã **đủ 240/240 khung**; đúng 720p, 24 fps và đúng một cú cắt tại 5,00 giây. So ảnh lấy trực tiếp từ file nén trước và sau điểm cắt, đầu/cuối và giữa mỗi cảnh. Đã kiểm hở mép ở 9 vị trí thời gian, lỗ trong vòng treo và tay đèn có alpha 0, bỏ lớp đèn/lá thực sự lộ nền. Dịch chuyển lớp lá khoảng −56 px và sương +60,5 px trong cảnh rộng; góc đèn đo trong lịch chuyển động xấp xỉ từ −4,58° đến +5,04°. File kiểm có cả phân bố chênh lệch khung, không chỉ thông tin container.

### Đánh giá hình/chuyển động của bản mẫu (Tốn tự chấm)
- **Chất liệu 2/2:** mảng gouache phẳng, dải trời loang, vệt chì ngắn trên đồi còn thấy trong bản MP4.
- **Nhịp kể 2/2:** từ khoảng rộng tĩnh sang một hành động nhỏ, chuyển ở đúng giây 5.
- **Chiều sâu 2/2:** lá và sương có chuyển động riêng, không dùng zoom cả ảnh thay cho parallax.
- **Đăng ký lớp 2/2:** đèn xoay quanh vòng treo đã kiểm ở các khung, nền không có đèn cũ chồng lại.
- **Độ khớp tỷ lệ với clip 1/2:** trạm bưu điện hơi lớn và hiệu ứng sương tiết chế hơn mẫu. Ưu tiên cảnh riêng đọc rõ, không sao chép bố cục.

**9/10 cho đoạn thử này.** Không phải review độc lập hay cam kết kết quả cho các cảnh khác. Chưa kiểm file khi import vào editor cụ thể, không có bài kiểm sound design (bản mẫu không âm thanh).
