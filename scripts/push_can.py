#!/usr/bin/env python3
"""Dựng video push căn 9:16 (3 tầng) từ file JSON, có giọng đọc."""
import argparse, asyncio, html, json, os, subprocess, sys, tempfile
from pathlib import Path

W, H = 1080, 1920
TOP, MID = 288, 902          # ~15% và ~47% chiều cao, theo VIDEO_PUSH_CAN.md mục 2
BOT = H - TOP - MID
BAT_BUOC = ["ma_can", "loai_can", "dt_thong_thuy", "huong", "gia_tts", "gia_tdc", "gia_htls", "ten_du_an"]
CSS = """*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;color:#fff;font-family:Montserrat,'Be Vietnam Pro','DejaVu Sans',sans-serif;background:transparent}
.nen{background:radial-gradient(circle at 15% 0,#14694a,#06331f 75%)}
.vang{color:#e8c87a}.khung{border:2px solid #c9a55c;border-radius:14px}
img{object-fit:contain}"""

def chay(*a):
    subprocess.run([str(x) for x in a], check=True, capture_output=True)

def giay(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                       check=True, capture_output=True, text=True)
    return float(r.stdout)

def doc_elevenlabs(text, voice_id, out):
    """Khoá do proxy chèn vào header xi-api-key, hoặc đặt ELEVENLABS_API_KEY trên máy riêng."""
    import urllib.error, urllib.request
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
        json.dumps({"text": text, "model_id": "eleven_v3", "language_code": "vi"}).encode(),
        {"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "proxy-injected")})
    try:
        out.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs lỗi {e.code}: {e.read().decode()[:300]}")

async def doc(text, voice, out):
    if voice.startswith("elevenlabs:"):
        return doc_elevenlabs(text, voice.split(":", 1)[1], out)
    import edge_tts
    from edge_tts import communicate
    ca = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
    if Path(ca).exists():
        communicate.SSL_CTX.load_verify_locations(ca)
    await edge_tts.Communicate(text, voice).save(str(out))

CHUYEN = 0.25  # giây chuyển mờ giữa hai cảnh khi "lien_mach"

def cat_lang(vao, ra):
    """Cắt khoảng lặng đầu và cuối để các câu nối liền nhau, chừa một nhịp nghỉ ngắn."""
    cat = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.04"
    chay("ffmpeg", "-y", "-i", vao, "-af", f"{cat},areverse,{cat},areverse,apad=pad_dur=0.12", "-ar", "44100", "-ac", "2", ra)
    return ra

def noi_lien(doan, dai, giongs, t, ra):
    """Chuyển mờ giữa các cảnh, đặt một đường tiếng liên tục lên trên."""
    vao, loc, truoc, moc = [], [], "0:v", 0.0
    for x in doan:
        vao += ["-i", x]
    for i in range(1, len(doan)):
        moc += dai[i - 1]
        loc.append(f"[{truoc}][{i}:v]xfade=transition=fade:duration={CHUYEN}:offset={moc:.3f}[x{i}]")
        truoc = f"x{i}"
    n = len(doan)
    for i in range(n):
        vao += ["-i", giongs[i]] if i in giongs else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        loc.append(f"[{n + i}:a]aresample=44100,apad,atrim=0:{dai[i]:.3f}[a{i}]")
    loc.append("".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,loudnorm=I=-14:TP=-1.5,aresample=44100[a]")
    loc.append(f"[{truoc}]format=yuv420p[v]")
    chay("ffmpeg", "-y", *vao, "-filter_complex", ";".join(loc), "-map", "[v]", "-map", "[a]", "-t", f"{sum(dai):.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", ra)

def kiem_tra(d, goc, nhap):
    thieu = [k for k in BAT_BUOC if not d.get(k)]
    if not d.get("chinh_sach") or any(not c.get("so") or not c.get("nhan") for c in d["chinh_sach"]):
        thieu.append("chinh_sach")
    if not d.get("canh"):
        sys.exit("Cần ít nhất một cảnh trong 'canh'.")
    anh = [d.get(k) for k in ("mat_bang_can", "mat_bang_tong", "logo_du_an", "logo_ssm")] + [c.get("anh") for c in d["canh"]]
    anh += [c.get("video") for c in d["canh"]]
    mat = [a for a in anh if a and not (goc / a).is_file()]
    if mat:
        sys.exit("Không tìm thấy ảnh: " + ", ".join(mat))
    thieu += [k for k in ("mat_bang_can", "mat_bang_tong") if not d.get(k)]
    if thieu and not nhap:
        sys.exit("Thiếu dữ liệu (không tự điền): " + ", ".join(thieu))

def anh_tag(goc, p, style):
    return f'<img src="{(goc / p).resolve().as_uri()}" style="{style}">' if p else ""

def trang_nen(d, goc):
    v = lambda k: html.escape(str(d.get(k) or "[...]"))
    bang = [("Loại căn", "loai_can"), ("DT thông thủy", "dt_thong_thuy"), ("Hướng BC", "huong"),
            ("Giá TTS", "gia_tts"), ("Giá TĐC", "gia_tdc"), ("Giá HTLS", "gia_htls")]
    if d.get("view"):
        bang.insert(3, ("View", "view"))
    hang = "".join(f'<div style="display:flex;justify-content:space-between;gap:10px"><span>{n}</span><b class="vang">{v(k)}</b></div>' for n, k in bang)
    cs = "".join(f'<div class="khung" style="flex:1 1 30%;padding:14px;text-align:center"><div style="font-size:24px">{html.escape(c.get("nhan") or "[...]")}</div>'
                 f'<div class="vang" style="font-size:52px;font-weight:800">{html.escape(c.get("so") or "[...]")}</div></div>' for c in d.get("chinh_sach") or [{}])
    ten = anh_tag(goc, d.get("logo_du_an"), "max-width:100%;max-height:90px") or f'<b class="vang" style="font-size:24px">{v("ten_du_an")}</b>'
    return f"""<style>{CSS}</style>
<div class="nen" style="height:{TOP}px;display:flex;align-items:center;padding:16px;gap:16px">
 <div style="width:290px"><div class="vang" style="font-size:46px;font-weight:800">{v("ma_can")}</div>
  {anh_tag(goc, d.get("mat_bang_can"), "width:290px;height:190px")}</div>
 <div style="width:260px;text-align:center">{ten}</div>
 <div class="khung" style="flex:1;padding:8px 14px;font-size:21px;line-height:1.5">{hang}</div>
</div>
<div style="height:{MID}px"></div>
<div class="nen" style="height:{BOT}px;padding:18px;display:flex;flex-direction:column;gap:14px">
 <div style="flex:1;min-height:0;text-align:center">{anh_tag(goc, d.get("mat_bang_tong"), "width:100%;height:100%")}</div>
 <div style="display:flex;flex-wrap:wrap;gap:12px">{cs}</div>
 <div style="font-size:20px;text-align:center;opacity:.85">{html.escape(d.get("ghi_chu") or "")}</div>
</div>"""

def trang_chu(c, d, goc):
    logo = anh_tag(goc, d.get("logo_ssm"), "position:absolute;right:24px;top:%dpx;width:150px" % (TOP + 20))
    chu = html.escape(c.get("khau_hieu") or "").replace("\n", "<br>")
    hop = (f'<div style="position:absolute;left:40px;right:40px;bottom:{BOT + 40}px"><div style="display:inline-block;'
           f'border:4px solid #f08a2c;background:rgba(0,0,0,.45);padding:18px 26px;font-size:50px;font-weight:800;'
           f'text-transform:uppercase;line-height:1.3">{chu}</div></div>') if chu else ""
    return f"<style>{CSS}</style><div style='height:{H}px'>{logo}{hop}</div>"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("du_lieu", type=Path)
    ap.add_argument("-o", "--ra", type=Path, default=Path("push_can.mp4"))
    ap.add_argument("--nhap", action="store_true", help="bản nháp xem bố cục, cho phép thiếu dữ liệu")
    ap.add_argument("--khong-giong", action="store_true")
    a = ap.parse_args()
    d = json.loads(a.du_lieu.read_text(encoding="utf-8"))
    goc = a.du_lieu.resolve().parent
    kiem_tra(d, goc, a.nhap)
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        # đọc giọng trước: asyncio.run không chạy được bên trong sync_playwright
        giongs = {}
        for i, c in enumerate(d["canh"]):
            if c.get("am_thanh") and not a.khong_giong:  # file giọng thu sẵn
                giongs[i] = (goc / c["am_thanh"]).resolve()
            elif c.get("loi_doc") and not a.khong_giong:
                giongs[i] = t / f"g{i}.mp3"
                asyncio.run(doc(c["loi_doc"], d.get("giong") or "vi-VN-NamMinhNeural", giongs[i]))
        if d.get("lien_mach"):
            giongs = {i: cat_lang(g, t / f"s{i}.wav") for i, g in giongs.items()}
        dung(a, d, goc, t, giongs, sync_playwright)
    print(f"{a.ra}: {giay(a.ra):.1f}s, {len(d['canh'])} cảnh")

def dung(a, d, goc, t, giongs, sync_playwright):
    with sync_playwright() as p:
        exe = "/opt/pw-browsers/chromium"  # dùng Chromium có sẵn nếu có
        b = p.chromium.launch(executable_path=exe if os.path.exists(exe) else None)
        pg = b.new_page(viewport={"width": W, "height": H})
        def chup(noi_dung, ten):
            (t / "p.html").write_text("<meta charset='utf-8'>" + noi_dung, encoding="utf-8")
            pg.goto((t / "p.html").as_uri())
            pg.screenshot(path=t / ten, omit_background=True)
            return t / ten
        nen = chup(trang_nen(d, goc), "nen.png")
        doan, cac_dai, lien = [], [], bool(d.get("lien_mach"))
        for i, c in enumerate(d["canh"]):
            giong = giongs.get(i)
            dai = max(3.0, giay(giong) + 0.4) if giong else float(c.get("giay") or 3)
            if lien and giong:
                dai = giay(giong)
            khung = round(dai * 30)
            cac_dai.append(khung / 30)
            if lien and i < len(d["canh"]) - 1:
                khung += round(CHUYEN * 30)  # phần dư để chuyển mờ sang cảnh sau
            chu = chup(trang_chu(c, d, goc), f"c{i}.png")
            vao = ["-loop", "1", "-framerate", "30", "-i", goc / c["anh"]] if c.get("anh") else \
                  ["-f", "lavfi", "-i", f"color=c=0x0a3d28:s={W}x{MID}:r=30"]
            if c.get("video"):  # đoạn quay sẵn: cắt vừa khung giữa, giữ hình cuối nếu lời dài hơn
                vao = ["-i", goc / c["video"]]
            am = ["-i", giong] if giong else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
            # phóng 2x trước zoompan để push-in không bị giật
            vua = (f"force_original_aspect_ratio=decrease,pad={W*2}:{MID*2}:(ow-iw)/2:0:color=0xf4efe6" if c.get("vua")
                   else f"force_original_aspect_ratio=increase,crop={W*2}:{MID*2}:(iw-ow)*{float(c.get('lech', 0.5))}:(ih-oh)/2")
            zoom = 0.04 if c.get("vua") else 0.12
            if c.get("video"):
                hinh = (f"[0:v]fps=30,scale={W}:{MID}:force_original_aspect_ratio=increase,"
                        f"crop={W}:{MID}:(iw-ow)*{float(c.get('lech', 0.5))}:(ih-oh)*{float(c.get('doc', 0.5))},"
                        f"setsar=1,tpad=stop_mode=clone:stop_duration={khung/30:.3f},")
            else:
                hinh = (f"[0:v]scale={W*2}:{MID*2}:{vua},"
                        f"zoompan=z='1+{zoom}*on/{khung}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{MID}:fps=30,")
            loc = (hinh +
                   f"pad={W}:{H}:0:{TOP}[m];[m][1:v]overlay[n];[2:v]fade=in:st=0.2:d=0.5:alpha=1[chu];"
                   f"[n][chu]overlay=shortest=0,format=yuv420p[v];[3:a]" + ("loudnorm=I=-14:TP=-1.5,aresample=44100," if giong else "") + "apad[a]")
            ra = t / f"d{i}.mp4"
            chay("ffmpeg", "-y", *vao, "-i", nen, "-loop", "1", "-framerate", "30", "-i", chu, *am,
                 "-filter_complex", loc, "-map", "[v]", "-map", "[a]", "-frames:v", khung, "-t", f"{khung/30:.3f}",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-ar", "44100", "-ac", "2", ra)
            doan.append(ra)
        b.close()
        if lien:
            noi_lien(doan, cac_dai, giongs, t, a.ra)
            return
        (t / "ds.txt").write_text("".join(f"file '{x}'\n" for x in doan))
        chay("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", t / "ds.txt", "-c", "copy", a.ra)

if __name__ == "__main__":
    main()
