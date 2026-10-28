# -*- coding: utf-8 -*-
"""
🎬 استوديو المهندس خالد — مولّد الفيديو بالذكاء الاصطناعي (مجاني 100%)
يعمل على Google Colab (GPU مجاني) أو على الكمبيوتر المحلي.
المالك: المهندس خالد سلمان — واتساب: 783701365 — © خالد سلمان 2027
"""
import os, time, random
import gradio as gr

from config import APP_TITLE, OWNER_NAME, WHATSAPP, COPYRIGHT, OUT_DIR
from agent import build_scene_prompts, maybe_translate, scenes_for_duration, STYLE_PRESETS
from video_engine import generate_clip
from composer import make_watermark, compose_final
from voice_engine import make_voice, AR_VOICES
from memory import log_job, load_history

os.makedirs(OUT_DIR, exist_ok=True)
WM_PATH = os.path.join(OUT_DIR, "watermark.png")
make_watermark(WM_PATH)

def _job(mode, prompt, image, duration, aspect, style, translate,
         voice_text, voice_gender, seed, progress=gr.Progress()):
    try:
        n = scenes_for_duration(duration)
        en_prompt = maybe_translate(prompt, translate)
        width, height = (704, 512) if aspect == "أفقي" else (512, 704)
        name = f"job_{time.strftime('%H%M%S')}_{random.randint(100, 999)}"
        clip_dir = os.path.join(OUT_DIR, "clips")
        os.makedirs(clip_dir, exist_ok=True)

        prompts = build_scene_prompts(en_prompt, n, style)
        clips = []
        for i, pr in enumerate(prompts):
            progress((i) / (n + 2), desc=f"🎬 توليد المشهد {i+1} من {n} ... قد يستغرق 3-8 دقائق")
            cp = os.path.join(clip_dir, f"{name}_s{i+1}.mp4")
            generate_clip(pr, cp, width, height, 121, 30, int(seed) + i,
                          image=image if mode == "image" else None)
            clips.append(cp)

        audio = None
        if voice_text and voice_text.strip():
            progress(n / (n + 2), desc="🔊 توليد الصوت العربي")
            audio = os.path.join(OUT_DIR, f"{name}.mp3")
            make_voice(voice_text, audio, voice_gender)

        final = os.path.join(OUT_DIR, f"{name}.mp4")
        progress((n + 1) / (n + 2), desc="🎞️ الدمج النهائي وطباعة الحقوق")
        compose_final(clips, audio, final, WM_PATH)

        log_job({"type": "نص" if mode == "text" else "صورة", "prompt": prompt, "file": final})
        progress(1.0, desc="✅ اكتمل! حمّل الفيديو من زر التنزيل في المشغل")
        return final, history_rows()
    except Exception as e:
        raise gr.Error(f"حدث خطأ: {e}")

def run_text(prompt, duration, aspect, style, translate, vtext, vgender, seed, progress=gr.Progress()):
    return _job("text", prompt, None, duration, aspect, style, translate, vtext, vgender, seed, progress)

def run_image(image, motion, duration, aspect, style, translate, vtext, vgender, seed, progress=gr.Progress()):
    return _job("image", motion, image, duration, aspect, style, translate, vtext, vgender, seed, progress)

def history_rows():
    rows = [[h.get("time",""), h.get("type",""), h.get("prompt","")[:60], h.get("file","")]
            for h in reversed(load_history())]
    return rows

CSS = "footer {visibility: hidden} .gradio-container {max-width: 900px !important; margin: auto}"

with gr.Blocks(title="استوديو المهندس خالد", css=CSS) as demo:
    gr.HTML(f"""
    <center>
      <h2>🎬 استوديو المهندس خالد — إنتاج الفيديو بالذكاء الاصطناعي</h2>
      <p>المالك: <b>{OWNER_NAME}</b> &nbsp;|&nbsp; واتساب: <b>{WHATSAPP}</b> &nbsp;|&nbsp; {COPYRIGHT}</p>
      <p><small>كل فيديو يُختم تلقائيًا باسم المالك وحقوقه — مجاني 100% بدون مفاتيح مدفوعة</small></p>
    </center>""")

    with gr.Tabs():
        with gr.Tab("🎬 نص إلى فيديو"):
            prompt_t = gr.Textbox(label="📝 صف المشهد (بالعربية أو الإنجليزية)", lines=3,
                                  placeholder="مثال: طائر ملوّن يطير فوق غابة خضراء وقت الغروب")
            with gr.Row():
                dur_t = gr.Slider(5, 40, value=10, step=5, label="المدة التقريبية (ثواني)")
                aspect_t = gr.Radio(["أفقي", "عمودي"], value="أفقي", label="اتجاه الفيديو")
            with gr.Row():
                style_t = gr.Dropdown(list(STYLE_PRESETS.keys()), value="سينمائي فاخر", label="الأسلوب البصري")
                translate_t = gr.Checkbox(value=True, label="ترجمة عربي→إنجليزي تلقائية")
            vt = gr.Textbox(label="🔊 نص التعليق الصوتي العربي (اختياري)", lines=2,
                            placeholder="اكتب ما تريد أن يقال صوتيًا فوق الفيديو")
            with gr.Row():
                vg = gr.Dropdown(list(AR_VOICES.keys()), value="رجل (فصحى)", label="الصوت")
                seed_t = gr.Number(value=42, label="Seed (اتركه ثابتًا لتكرار نفس النتيجة)")
            btn_t = gr.Button("🚀 إنشاء الفيديو", variant="primary")

        with gr.Tab("🖼️ صورة إلى فيديو"):
            img_i = gr.Image(label="ارفع الصورة", type="pil")
            motion_i = gr.Textbox(label="📝 كيف تتحرك الصورة؟", lines=2,
                                  placeholder="مثال: الشجرة تتمايل مع النسيم والغيوم تتحرك خلفها")
            with gr.Row():
                dur_i = gr.Slider(5, 40, value=10, step=5, label="المدة التقريبية (ثواني)")
                aspect_i = gr.Radio(["أفقي", "عمودي"], value="أفقي", label="اتجاه الفيديو")
            with gr.Row():
                style_i = gr.Dropdown(list(STYLE_PRESETS.keys()), value="سينمائي فاخر", label="الأسلوب البصري")
                translate_i = gr.Checkbox(value=True, label="ترجمة عربي→إنجليزي تلقائية")
            vi = gr.Textbox(label="🔊 نص التعليق الصوتي العربي (اختياري)", lines=2)
            with gr.Row():
                vgi = gr.Dropdown(list(AR_VOICES.keys()), value="رجل (فصحى)", label="الصوت")
                seedi = gr.Number(value=42, label="Seed")
            btn_i = gr.Button("🚀 تحريك الصورة", variant="primary")

        with gr.Tab("📜 سجل الأعمال"):
            hist = gr.Dataframe(headers=["الوقت", "النوع", "الوصف", "الملف"], interactive=False,
                                value=history_rows())
            gr.Button("🔄 تحديث السجل").click(lambda: history_rows(), None, hist)

    out_v = gr.Video(label="الفيديو النهائي — اضغط زر التنزيل داخل المشغل لحفظه على جهازك")

    btn_t.click(run_text,
                [prompt_t, dur_t, aspect_t, style_t, translate_t, vt, vg, seed_t],
                [out_v, hist])
    btn_i.click(run_image,
                [img_i, motion_i, dur_i, aspect_i, style_i, translate_i, vi, vgi, seedi],
                [out_v, hist])
    demo.load(lambda: history_rows(), None, hist)

if __name__ == "__main__":
    print("⏳ جارٍ التشغيل ... انتظر ظهور الرابط العام (قد يستغرق دقيقة أول مرة)")
    demo.launch(share=True)
