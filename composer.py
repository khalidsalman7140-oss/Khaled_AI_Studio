# -*- coding: utf-8 -*-
"""المخرج النهائي: دمج المقاطع + إلحاق الصوت + طباعة الحقوق داخل الفيديو"""
import os
import subprocess
import urllib.request
from PIL import ImageFont, ImageDraw, Image
import arabic_reshaper
from bidi.algorithm import get_display
from config import FOOTER_LINES

FONT_URLS = [
    "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/NotoSansArabic/NotoSansArabic-Regular.ttf",
    "https://github.com/notofonts/notofonts.github.io/raw/main/fonts/NotoSansArabic/hinted/ttf/NotoSansArabic-Regular.ttf",
]
FALLBACK_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def ensure_font(path="NotoSansArabic-Regular.ttf"):
    if os.path.exists(path):
        return path
    for url in FONT_URLS:
        try:
            urllib.request.urlretrieve(url, path)
            return path
        except Exception:
            continue
    return FALLBACK_FONT

def _ar(text):
    return get_display(arabic_reshaper.reshape(text))

def make_watermark(png_path):
    """يصنع صورة PNG شفافة فيها اسم المالك + الواتساب + الحقوق (بالعربية الصحيحة)."""
    font_path = ensure_font()
    try:
        font = ImageFont.truetype(font_path, 26)
    except Exception:
        font = ImageFont.load_default()
    tmp = Image.new("RGBA", (10, 10)); d0 = ImageDraw.Draw(tmp)
    lines = [_ar(t) for t in FOOTER_LINES]
    w = int(max(d0.textlength(t, font=font) for t in lines)) + 40
    h = 36 * len(lines) + 28
    img = Image.new("RGBA", (w, h), (0, 0, 0, 115))
    d = ImageDraw.Draw(img)
    y = 14
    for t in lines:
        d.text((20, y), t, font=font, fill=(255, 255, 255, 240))
        y += 36
    img.save(png_path)
    return png_path

def _run(cmd):
    subprocess.run(cmd, check=True)

def concat_clips(paths, out_path):
    if len(paths) == 1:
        if paths[0] != out_path:
            import shutil; shutil.copy(paths[0], out_path)
        return out_path
    lst = out_path + ".txt"
    with open(lst, "w") as f:
        for p in paths:
            f.write("file '%s'\n" % os.path.abspath(p))
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out_path])
    return out_path

def mux_audio(video, audio, out_path):
    if audio and os.path.exists(audio):
        _run(["ffmpeg", "-y", "-i", video, "-i", audio,
              "-filter_complex", "[1:a]apad", "-map", "0:v", "-map", "1:a",
              "-c:v", "copy", "-c:a", "aac", "-shortest", out_path])
    else:
        import shutil; shutil.copy(video, out_path)
    return out_path

def overlay_watermark(video, wm, out_path):
    _run(["ffmpeg", "-y", "-i", video, "-i", wm,
          "-filter_complex", "overlay=W-w-16:H-h-16", "-c:a", "copy", out_path])
    return out_path

def compose_final(clips, audio, final_path, wm_path):
    os.makedirs(os.path.dirname(final_path) or ".", exist_ok=True)
    silent = final_path + "_s.mp4"
    concat_clips(clips, silent)
    with_audio = final_path + "_a.mp4"
    mux_audio(silent, audio, with_audio)
    overlay_watermark(with_audio, wm_path, final_path)
    for tmp in (silent, with_audio):
        try: os.remove(tmp)
        except OSError: pass
    return final_path
