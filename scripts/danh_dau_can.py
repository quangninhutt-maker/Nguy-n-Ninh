#!/usr/bin/env python3
"""Thắp sáng ô căn trên đoạn quay flycam, bám theo toà nhà qua từng khung hình.

Toạ độ ô (--o x0,y0,x1,y1) lấy trên ảnh gốc đã dùng để dựng đoạn quay.
"""
import argparse, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("anh_goc"); ap.add_argument("-o", "--ra", required=True)
ap.add_argument("--o", required=True, help="x0,y0,x1,y1 trên ảnh gốc")
ap.add_argument("--nhan", required=True)
a = ap.parse_args()
x0, y0, x1, y1 = map(float, a.o.split(","))
goc = cv2.imread(a.anh_goc)
sift = cv2.SIFT_create(6000)
# chỉ lấy điểm quanh toà nhà để phối cảnh khớp đúng mặt đứng
vung = np.zeros(goc.shape[:2], np.uint8)
cx, cy, ban = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 8
vung[int(max(cy - ban, 0)):int(cy + ban), int(max(cx - ban, 0)):int(cx + ban)] = 255
kg, dg = sift.detectAndCompute(cv2.cvtColor(goc, cv2.COLOR_BGR2GRAY), vung)
o = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]).reshape(-1, 1, 2)

cap = cv2.VideoCapture(a.video)
w, h, fps = int(cap.get(3)), int(cap.get(4)), cap.get(5)
khung, goc4 = [], []
while True:
    ok, f = cap.read()
    if not ok:
        break
    kf, df = sift.detectAndCompute(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None)
    q = None
    if df is not None:
        tot = [m for m, n in cv2.BFMatcher().knnMatch(dg, df, k=2) if m.distance < 0.75 * n.distance]
        if len(tot) >= 12:
            H, _ = cv2.findHomography(np.float32([kg[m.queryIdx].pt for m in tot]),
                                      np.float32([kf[m.trainIdx].pt for m in tot]), cv2.RANSAC, 3)
            if H is not None:
                q = cv2.perspectiveTransform(o, H).reshape(4, 2)
    khung.append(f); goc4.append(q)
co = [i for i, q in enumerate(goc4) if q is not None]
if len(co) < len(khung) * 0.6:
    sys.exit(f"Chỉ bám được {len(co)}/{len(khung)} khung; kiểm tra lại ảnh gốc hoặc đoạn quay.")
# nội suy khung bị hụt và làm mượt để ô sáng không rung
P = np.stack([np.interp(range(len(khung)), co, [goc4[i][j // 2, j % 2] for i in co]) for j in range(8)], 1)
P = np.stack([np.median(P[max(i - 7, 0):i + 8], 0) for i in range(len(P))])

font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", max(20, w // 26))
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps),
                       "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", a.ra], stdin=subprocess.PIPE)
for i, f in enumerate(khung):
    q = P[i].reshape(4, 2).astype(np.int32)
    t = i / fps
    sang = min(1.0, max(0.0, (t - 0.6) / 0.6)) * (0.85 + 0.15 * np.sin(t * 5))  # bật đèn rồi thở nhẹ
    m = np.zeros((h, w), np.float32); cv2.fillConvexPoly(m, q, 1.0)
    quang = np.clip(cv2.GaussianBlur(m, (0, 0), w / 90) * 2.2, 0, 1)
    den = np.array([90, 215, 255], np.float32)
    g = f.astype(np.float32)
    g += (den - g) * (quang * 0.55 * sang)[..., None]
    g += (np.array([190, 245, 255], np.float32) - g) * (m * 0.85 * sang)[..., None]
    g = g.clip(0, 255).astype(np.uint8)
    if sang > 0:
        cv2.polylines(g, [q], True, (40, 150, 255), 2, cv2.LINE_AA)
        im = Image.fromarray(g[:, :, ::-1]); d = ImageDraw.Draw(im)
        px, py = q[:, 0].max(), int(q[:, 1].mean())
        tx = min(px + w // 14, w - int(d.textlength(a.nhan, font)) - 24)
        ty = py - h // 14
        d.line([(px, py), (tx, ty)], fill=(255, 200, 60), width=3)
        bb = d.textbbox((tx, ty), a.nhan, font=font, anchor="ls")
        d.rounded_rectangle([bb[0] - 12, bb[1] - 10, bb[2] + 12, bb[3] + 10], 8, fill=(170, 20, 25), outline=(255, 200, 60), width=2)
        d.text((tx, ty), a.nhan, font=font, fill="white", anchor="ls")
        g = np.array(im)[:, :, ::-1]
    ff.stdin.write(np.ascontiguousarray(g).tobytes())
ff.stdin.close(); ff.wait()
print(f"{a.ra}: bám {len(co)}/{len(khung)} khung")
