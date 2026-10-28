# -*- coding: utf-8 -*-
"""ذاكرة المشروع: سجل دائم لكل الأعمال داخل مجلد outputs/history.json"""
import os, json, time
from config import OUT_DIR

def _path():
    return os.path.join(OUT_DIR, "history.json")

def log_job(entry):
    os.makedirs(OUT_DIR, exist_ok=True)
    data = load_history()
    entry = dict(entry)
    entry["time"] = time.strftime("%Y-%m-%d %H:%M")
    data.append(entry)
    with open(_path(), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

def load_history():
    p = _path()
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []
