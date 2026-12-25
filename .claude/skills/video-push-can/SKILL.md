---
name: video-push-can
description: Làm video push căn dọc 9:16 ba tầng, có giọng đọc, từ một file dữ liệu JSON. Dùng khi người dùng nói "video push căn".
---

# Video push căn

Đọc `VIDEO_PUSH_CAN.md` trước; skill này chỉ là quy trình dựng.

1. Xin người dùng: mã căn, loại căn, DT thông thủy, hướng, giá TTS/TĐC/HTLS, chính sách, mặt bằng căn, mặt bằng tổng thể, logo, ảnh cho từng cảnh.
2. Chép `scripts/push_can_mau.json` ra file mới, điền dữ liệu (đường dẫn ảnh tính từ thư mục chứa file JSON).
3. Viết lời đọc và khẩu hiệu từng cảnh theo cấu trúc mục 4 của quy chuẩn.
4. Dựng: `python3 scripts/push_can.py du_lieu.json -o ra.mp4`
   (`--nhap` cho phép thiếu dữ liệu, điền `[...]`, chỉ để xem bố cục.)
5. Chấm bằng `cham-video`.

Tùy chọn mỗi cảnh: `"vua": true` hiện trọn ảnh (mặt bằng); `"lech": 0..1` chọn phần giữ lại khi cắt ngang (để không mất ghim vị trí căn).
`"am_thanh": "c1.mp3"` dùng file giọng có sẵn thay cho máy đọc.
`"lien_mach": true` (cấp ngoài cùng): giọng liền một mạch, hình chuyển mờ theo lời.
Cảnh flycam: khoá `video` thay `anh` (chỉnh `lech`, `doc`). Thắp sáng ô căn bằng `scripts/danh_dau_can.py`; tính vị trí tầng theo tổng số tầng trong bảng hàng, không ước bằng mắt.
Phiếu tính giá có thể có hai mức (giá chuẩn và giá sau ưu đãi): hỏi dùng mức nào, hoặc dựng cả hai và ghi rõ điều kiện.

Cần: `ffmpeg`, `playwright`, `edge-tts`.
