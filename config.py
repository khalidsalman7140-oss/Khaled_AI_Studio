# -*- coding: utf-8 -*-
"""الإعدادات العامة — استوديو المهندس خالد"""

OWNER_NAME  = "المهندس خالد سلمان"
WHATSAPP    = "783701365"
COPYRIGHT   = "© خالد سلمان 2027"
APP_TITLE   = "🎬 استوديو المهندس خالد — مولّد الفيديو بالذكاء الاصطناعي"

# السطور التي تُطبع داخل كل فيديو (علامة مائية عربية)
FOOTER_LINES = [
    f"إصدار {OWNER_NAME}",
    f"واتساب: {WHATSAPP}",
    COPYRIGHT,
]

MODEL_ID = "Lightricks/LTX-Video"   # نموذج مفتوح المصدر مجاني 100%
OUT_DIR  = "outputs"

NEGATIVE = ("worst quality, inconsistent motion, blurry, jittery, distorted, "
            "morphing, static frame, low resolution, extra limbs, watermark, text, logo")
