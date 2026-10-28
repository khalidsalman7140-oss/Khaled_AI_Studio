# -*- coding: utf-8 -*-
"""محرك الصوت العربي — مجاني عبر edge-tts (أصوات مايكروسوفت، جودة عربية ممتازة)"""
import asyncio
import edge_tts

AR_VOICES = {
    "رجل (فصحى)":       "ar-SA-HamedNeural",
    "امرأة (فصحى)":     "ar-EG-SalmaNeural",
    "رجل (مصري)":       "ar-EG-ShakirNeural",
    "امرأة (سعودية)":   "ar-SA-ZariyahNeural",
}

def make_voice(text, out_path, voice_key="رجل (فصحى)", rate="+0%"):
    """يولّد ملف صوت MP3 من نص عربي. يعيد None لو النص فارغ."""
    if not text or not text.strip():
        return None
    voice = AR_VOICES.get(voice_key, "ar-SA-HamedNeural")
    async def _run():
        await edge_tts.Communicate(text, voice, rate=rate).save(out_path)
    asyncio.run(_run())
    return out_path
