# Review art direction · Video reference preset

**Duyệt cho ảnh tĩnh: 9/10 cảnh rộng sau sửa, 9/10 cảnh cận.** Tốn tự chấm sau khi quan sát đầu [video tham chiếu](https://www.facebook.com/share/v/1EAUxU14Dn/) ở khoảng 0:03, 0:06 và 0:09. Đây không phải review độc lập từ subagent 6.3 Ultra.

> **Cập nhật bộ benchmark 9 ca chuẩn hóa:** Xem kết quả đối chứng A/B và holdout tái lập được tại [Eval-report.md](Eval-report.md) ([General-still-metrics.json](General-still-metrics.json)).

## Phương pháp
Sinh bằng cùng một công cụ ImageGen, diễn đạt đặc điểm clip bằng chữ, không đưa khung video vào tool. Giữ cùng đề cho A và B. C kiểm thử cú máy cận, không có đối chứng riêng. D là một lượt sửa có chủ đích cho B, không thay thế điểm lần đầu. Chấm bằng ảnh, không lấy lại 35/36 của test tổng quát. Mỗi tiêu chí 0–2. Ngưỡng phát hành cho từng ảnh: ≥8/10, Sạch/đúng đề =2 và Bố cục/Nét tay ≥1; 16:9 sai số tối đa 1%. Bài chấm chỉ xét **ảnh tĩnh**.

| Ảnh | Bố cục | Màu | Nét tay | Kể chuyện | Sạch/đúng đề | Tổng |
|---|---:|---:|---:|---:|---:|---:|
| A · Style tổng quát, cảnh rộng | 1 | 1 | 1 | 2 | 2 | **7/10** |
| B · Preset clip, cảnh rộng lần đầu | 1 | 2 | 1 | 2 | 2 | **8/10** |
| C · Preset clip, cảnh cận | 2 | 2 | 1 | 2 | 2 | **9/10** |
| D · Preset clip, cảnh rộng sửa nét chì | 1 | 2 | 2 | 2 | 2 | **9/10** |

- **A:** hình đẹp nhưng có chiều sâu tả thực hơn mẫu, hoa và mái nhà giành chỗ với đồi; màu sương trộn nhiều giữa các lớp.  
- **B:** đọc rõ mảng petrol cạnh đồi rêu, trời có khoảng thở, nhưng các cung chì dài đều như bản đồ; nhà vẫn chiếm khoảng 1/6 chiều ngang, lớn hơn đích thử dưới 1/10.  
- **C:** đèn vàng hổ phách nổi bật, mặt đọc được ở ảnh thu nhỏ, vệt gió đơn giản. Chì trên kính còn khá đều nên không chấm trọn phần nét tay. Không cần đưa ảnh cảnh rộng vào để tạo cảnh cận; chưa kiểm chứng nối giữa hai ảnh thành video.  
- **D:** vệt chì ngắn và đứt theo từng cụm, tương phản ngon hơn trên nền petrol. Nhà vẫn hơi lớn so với tỷ lệ tiểu cảnh của clip, nên không tăng điểm bố cục. Đây là nguyên tắc về cách dùng nét, không phải quy tắc bắt mọi cảnh phải thêm nhà/cây hoặc sao chép góc máy.  

Bốn ảnh native 1672×941 (sai số so với 16:9 khoảng 0,05%), không crop. Ảnh đối chứng trong gói là JPEG để xem, kích thước native được kiểm trên PNG gốc. Không đo khả năng giữ nét qua nhiều seed, nhịp chuyển động, tách layer xuất video hay chất lượng khi chạy bằng Gemini. Giữ preset video tách khỏi style tổng quát để không vô tình làm những cảnh khác phẳng quá.
