# -*- coding: utf-8 -*-
"""محرك توليد الفيديو — نسخة نظيفة ومستقرة (بدون مشاكل مكتبة diffusers)"""
import torch
from PIL import Image
from diffusers.utils import export_to_video
from config import MODEL_ID, NEGATIVE

_t2v = None
_i2v = None

def _load(cls_name):
    # تحميل آمن ومستقر يتجاوز أي مشاكل في التوافقية
    from diffusers import DiffusionPipeline
    pipe = DiffusionPipeline.from_pretrained(MODEL_ID, torch_dtype=torch.float16)
    pipe.to("cuda")
    try: pipe.enable_vae_slicing()
    except Exception: pass
    try: pipe.enable_vae_tiling()
    except Exception: pass
    return pipe

def get_t2v():
    global _t2v
    if _t2v is None:
        _t2v = _load("LTXVideoPipeline")
    return _t2v

def get_i2v():
    global _i2v
    if _i2v is None:
        _i2v = _load("LTXImageToVideoPipeline")
    return _i2v

def _fit_image(img, w, h):
    """قصّ مركزي حتى تتناسب الصورة مع أبعاد الفيديو دون تشويه."""
    img = img.convert("RGB")
    iw, ih = img.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    x, y = (nw - w) // 2, (nh - h) // 2
    return img.crop((x, y, x + w, y + h))

def generate_clip(prompt, out_path, width=704, height=512, num_frames=121,
                  steps=30, seed=0, image=None):
    """يولّد مقطعاً واحداً (~5 ثوانٍ). لو مرت صورة -> تحريكها، وإلا -> نص الى فيديو."""
    g = torch.Generator(device="cuda").manual_seed(int(seed))
    if image is not None:
        pipe = get_i2v()
        img = _fit_image(image, width, height)
        out = pipe(image=img, prompt=prompt, negative_prompt=NEGATIVE,
                   height=height, width=width, num_frames=num_frames,
                   num_inference_steps=steps, guidance_scale=3.0, generator=g)
    else:
        pipe = get_t2v()
        out = pipe(prompt=prompt, negative_prompt=NEGATIVE,
                   height=height, width=width, num_frames=num_frames,
                   num_inference_steps=steps, guidance_scale=3.0, generator=g)
    export_to_video(out.frames[0], out_path, fps=24)
    return out_pathس