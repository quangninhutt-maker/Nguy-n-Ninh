#!/usr/bin/env python3
"""Gọi Gemini Omni tạo một clip từ lệnh chữ (và ảnh). CHƯA chạy thử thật: chưa có khoá hợp lệ.
Khoá do proxy chèn vào header x-goog-api-key, hoặc đặt biến GEMINI_API_KEY trên máy riêng."""
import argparse, base64, json, mimetypes, os, sys, urllib.error, urllib.request
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("lenh")
ap.add_argument("--anh", action="append", default=[], type=Path)
ap.add_argument("--giay", type=int, default=5, choices=range(3, 16))
ap.add_argument("--ti-le", default="9:16", choices=["9:16", "16:9"])
ap.add_argument("-o", "--ra", type=Path, default=Path("clip.mp4"))
ap.add_argument("--dong-y-tra-phi", action="store_true", help="bắt buộc: mỗi giây video đều tính tiền")
a = ap.parse_args()
if not a.dong_y_tra_phi:
    sys.exit(f"Ước tính {a.giay} giây x ~0,07 USD = {a.giay * 0.07:.2f} USD (720p). Thêm --dong-y-tra-phi để chạy.")
vao = [{"type": "image", "mime_type": mimetypes.guess_type(p.name)[0] or "image/jpeg",
        "data": base64.b64encode(p.read_bytes()).decode()} for p in a.anh]
vao.append({"type": "text", "text": a.lenh})
body = {"model": "gemini-omni-1.2-flash", "input": vao,
        "response_format": {"type": "video", "aspect_ratio": a.ti_le, "duration": f"{a.giay}s"}}
req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", json.dumps(body).encode(),
                             {"Content-Type": "application/json", "x-goog-api-key": os.environ.get("GEMINI_API_KEY", "proxy-injected")})
try:
    res = json.load(urllib.request.urlopen(req, timeout=600))
except urllib.error.HTTPError as e:
    sys.exit(f"Lỗi {e.code}: {e.read().decode()[:800]}")
for step in res.get("steps", []):
    for c in step.get("content", []):
        if c.get("type") == "video" and c.get("data"):
            a.ra.write_bytes(base64.b64decode(c["data"]))
            sys.exit(print(f"Đã lưu {a.ra}"))
sys.exit("Không thấy video trong phản hồi: " + json.dumps(res)[:800])
