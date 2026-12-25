---
name: giong-doc-viet
description: Tạo giọng đọc tiếng Việt cho video bán hàng và viết lời đọc để máy đọc đúng.
---

# Giọng đọc tiếng Việt

## Công cụ
| Engine | Giọng | Ghi chú |
|---|---|---|
| `edge` (đang chạy được) | `vi-VN-NamMinhNeural` (nam), `vi-VN-HoaiMyNeural` (nữ) | Gói `edge-tts`, dịch vụ đọc của Microsoft Edge qua đường không chính thức, có thể ngừng bất cứ lúc nào |
| `gemini` (cần khoá) | `gemini-3.8-flash-tts`, ví dụ `Sulafat` (ấm), `Kore` (chắc), `Charon` (cung cấp thông tin) | Có hỗ trợ tiếng Việt; chỉnh cảm xúc qua ô `style`, lời thoại được đọc nguyên văn |

ElevenLabs: đặt `"giong": "elevenlabs:<voice_id>"` trong file JSON (model `eleven_v3`, có tiếng Việt). Cần khoá bắt đầu bằng `sk_` cho `api.elevenlabs.io`. Chưa chạy thử thật.

Nguồn Gemini TTS: https://aistudio.google.com/docs/speech-generation

## Đọc bằng giọng của chính người dùng (chạy trong máy, miễn phí)
`pip install vieneu` (Apache-2.0). Cắt 3–8 giây giọng mẫu sạch, `tts.add_voice("ten", mau.wav)`, rồi `tts.save(tts.infer(cau, voice="ten"), ra.wav)` và đưa file vào `am_thanh`.
- Chỉ nhân bản giọng của chính người dùng, từ file họ tự gửi. Không commit file giọng.
- Tên riêng nước ngoài dễ đọc sai: tạo vài bản, nhận dạng lại bằng `faster-whisper` rồi chọn, và nhờ người dùng nghe duyệt.

## Viết lời đọc
- Viết số thành chữ: "một phẩy tám tỷ", "quý ba năm hai nghìn không trăm hai mươi tám".
- Mã căn đọc rời: "Y hai, chín, không ba".
- Câu ngắn, mỗi cảnh một ý. Đọc thử, nghe lại tên riêng tiếng Anh/Pháp (LUMIÈRE → phiên âm nếu máy đọc sai).
- Thời lượng cảnh lấy theo độ dài giọng đọc, không ép giọng theo cảnh.
