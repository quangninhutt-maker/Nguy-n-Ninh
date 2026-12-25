---
name: cham-video
description: Chấm video đã dựng trước khi giao - đối chiếu số liệu, bố cục, giọng đọc, quy chuẩn.
---

# Chấm video

Trích khung: `ffmpeg -i ra.mp4 -vf fps=1/3 khung_%02d.png`, rồi xem từng khung.

Đạt khi tất cả đều đúng:
- [ ] Mọi con số trên hình và trong lời đọc khớp dữ liệu người dùng đưa.
- [ ] Đúng tỉ lệ, độ phân giải, bố cục của bộ quy chuẩn.
- [ ] Chữ không bị cắt, không đè nhau, đọc được trên điện thoại; dấu tiếng Việt đúng.
- [ ] Cảnh AI không thêm/bớt công trình, nội thất, không có chữ rác hay logo lạ.
- [ ] Giọng đọc đủ câu, không bị cắt cuối cảnh.
- [ ] Chính sách còn hiệu lực (hỏi người dùng nếu có mốc ngày đã qua).

Claude không nghe được âm thanh: nhờ người dùng nghe duyệt giọng và phát âm tên riêng.
