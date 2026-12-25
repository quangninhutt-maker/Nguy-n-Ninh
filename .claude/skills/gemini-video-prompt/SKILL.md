---
name: gemini-video-prompt
description: Cách viết lệnh cho Gemini Omni (tạo và sửa video) để ra đúng cảnh mong muốn. Dùng khi cần Gemini làm cảnh chuyển động từ chữ hoặc ảnh.
---

# Viết lệnh cho Gemini Omni

Nguồn: https://aistudio.google.com/docs/omni (đọc 25/12/2026). Model đổi nhanh — kiểm tra lại trang này trước khi chạy đợt lớn. Veo 3.1 bản preview trên Gemini API đã ngừng ngày 22/10/2026.

## Thông số (`gemini-omni-1.2-flash`)
- 3–15 giây mỗi clip (mặc định 10); nối dài tối đa 30 giây. 16:9 hoặc 9:16. 720p mặc định; 1080p/4K là phóng to.
- Tối đa 6 ảnh tham chiếu. Không nhận file âm thanh làm mẫu giọng. Không sửa được giọng.
- Trả phí, khoảng 0,07 USD/giây ở 720p. Không có gói miễn phí.
- Tiếng Anh được hỗ trợ đầy đủ; ngôn ngữ khác chưa được đánh giá.

## Công thức lệnh (viết bằng tiếng Anh)
`[Liền cảnh hay nhiều cảnh] + [chủ thể] + [hành động] + [máy quay] + [ánh sáng, màu] + [âm thanh] + [điều cấm]`

Quy tắc:
- Mặc định Omni tự cắt nhiều cảnh. Muốn một cảnh: `single continuous shot, no scene cuts`.
- Không có ô "negative prompt": viết thẳng `no dialogue, no text, no watermark` vào lệnh.
- Ảnh → video: tả rõ máy quay, vật chuyển động, hiệu ứng; đừng viết "make it move".
- Theo giây: `[0-3s] ... [3-6s] ...`.
- Mô tả bằng lời ảnh nào dùng làm gì; không dùng thẻ `<IMAGE_REF_0>`.
- Sửa clip: câu ngắn + `Keep everything else the same.`
- **Không để Omni vẽ giá, mã căn, tiếng Việt, logo** — thêm lúc dựng.
- **Không để Omni tự thêm tiện ích/công trình** không có trong ảnh gốc: `do not add or remove any architecture`.

## Mẫu cho bất động sản
Phối cảnh ngoại thất:
> Single continuous shot, no scene cuts. Animate this architectural rendering: slow aerial push-in toward the towers, water ripples gently, trees sway slightly, warm golden-hour light. Do not add, remove or reshape any building. No people talking, no dialogue, no text, no watermark.

Nội thất:
> Single continuous shot. Slow gimbal slide from left to right at eye level through this living room, soft daylight through the glass, warm 3000K lamps. Keep furniture and layout exactly as in the image. No people, no dialogue, no text.

## Chạy
`python3 scripts/gemini_video.py "lệnh" --anh phoi_canh.jpg --giay 5 --ti-le 9:16 -o clip.mp4 --dong-y-tra-phi`
Chỉ thêm `--dong-y-tra-phi` sau khi người dùng đồng ý chi phí. Script chưa được chạy thử thật.
