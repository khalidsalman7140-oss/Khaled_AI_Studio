# -*- coding: utf-8 -*-
"""وكيل البرومبت: يحوّل طلبك العربي إلى أوامر سينمائية احترافية بالإنجليزية"""
import re

AR_RE = re.compile(r"[\u0600-\u06FF]")
_translator = None

def _get_translator():
    global _translator
    if _translator is None:
        from transformers import pipeline
        _translator = pipeline("translation", model="Helsinki-NLP/opus-mt-ar-en")
    return _translator

def maybe_translate(text, do_translate=True):
    """ترجمة عربي->إنجليزي (نموذج مجاني يعمل داخل كولاب). لو فشلت يستخدم النص كما هو."""
    if do_translate and AR_RE.search(text or ""):
        try:
            return _get_translator()(text, max_length=512)[0]["translation_text"]
        except Exception as e:
            print("⚠️ الترجمة التلقائية فشلت، سيتم استخدام النص كما هو:", e)
    return text

STYLE_PRESETS = {
    "سينمائي فاخر":   "epic cinematic film, dramatic volumetric lighting, shallow depth of field, film grain, 35mm",
    "واقعي طبيعي":    "ultra realistic, natural lighting, documentary style, true to life colors",
    "أنيمي":          "beautiful anime style, vibrant colors, studio quality animation, smooth motion",
    "إعلان تجاري":    "sleek commercial advertisement, glossy professional product shot, clean studio lighting",
}

def build_scene_prompts(user_prompt, n_scenes, style_key):
    """يولّد برومبت لكل مشهد بحيث تتصل المشاهد كقصة واحدة."""
    base = (user_prompt or "").strip().rstrip(".")
    style = STYLE_PRESETS.get(style_key, STYLE_PRESETS["سينمائي فاخر"])
    prompts = []
    for i in range(n_scenes):
        if n_scenes > 1:
            prompts.append(
                f"{base}, {style}, scene {i+1} of {n_scenes}, continuous seamless story, "
                f"varied dynamic camera movement, consistent subject"
            )
        else:
            prompts.append(f"{base}, {style}")
    return prompts

def scenes_for_duration(seconds):
    """كل مقطع يولّده النموذج ≈ 5 ثوانٍ (121 إطاراً). نحسب عدد المشاهد المطلوب."""
    return max(1, min(8, round(int(seconds) / 5)))
