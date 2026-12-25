---
name: video-bo-nao
description: Điểm vào cho MỌI yêu cầu làm video. Phân tích yêu cầu, chọn bộ quy chuẩn, gom dữ liệu còn thiếu, giao việc cho Gemini / công cụ dựng, rồi chấm và sửa.
---

# Bộ não sản xuất video

Claude là đạo diễn: ra lệnh, kiểm tra, sửa. Gemini là tay máy và diễn viên giọng.

## Quy trình
1. **Chọn quy chuẩn** theo bảng trong `CLAUDE.md`. Không rõ bộ nào → hỏi.
2. **Gom dữ liệu**: liệt kê đúng phần "biến số" của quy chuẩn. Thiếu giá, diện tích, chính sách → hỏi, không bịa.
3. **Chia việc cho đúng công cụ** (bảng dưới).
4. **Viết kịch bản + bảng cảnh**: mỗi cảnh có giây, hình, chuyển động, lời đọc, chữ trên màn.
5. **Ước tính chi phí** nếu gọi Gemini tạo video (trả phí theo giây) và xin đồng ý trước khi chạy.
6. **Dựng nháp → chấm** bằng skill `cham-video` → sửa → giao bản cuối.

## Ai làm phần nào
| Phần | Công cụ | Lý do |
|---|---|---|
| Chữ, số, giá, bảng, mặt bằng, logo | Dựng bằng code (HTML + ffmpeg) | Phải đúng từng ký tự |
| Cảnh chuyển động từ phối cảnh / ảnh thật | Gemini Omni (`gemini-video-prompt`) | Đẹp hơn zoom ảnh tĩnh |
| Giọng đọc | `giong-doc-viet` | |
| Ghép, cắt, nhạc | ffmpeg | |

## Kỹ năng theo thể loại
- Push căn → `video-push-can`
- SSM NEO người dẫn → `VIDEO_STYLE_MASTER.md`
- Global Gate → `VIDEO_GLOBAL_GATE.md`
- Tiến độ dự án → `VIDEO_TIEN_DO_DU_AN.md`
