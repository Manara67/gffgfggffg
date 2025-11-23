import os
import base64
import mimetypes
from flask import Flask, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
import webbrowser

# ------------------------------
# تحميل متغيرات البيئة
# ------------------------------
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# ------------------------------
# إنشاء تطبيق Flask
# ------------------------------
app = Flask(__name__)

# ------------------------------
# عميل OpenAI
# ------------------------------
client = OpenAI(api_key=OPENAI_API_KEY)

# ------------------------------
# HTML مدمج داخل Flask
# ------------------------------
HTML_PAGE = """<html lang="ar"> ... ضع هنا كامل كود HTML المدمج السابق ... </html>"""
# يمكنك الاحتفاظ بكود HTML كما هو من كودك السابق

# ------------------------------
# صفحة البداية
# ------------------------------
@app.route("/")
def index():
    return HTML_PAGE

# ------------------------------
# API: نص + صورة + ملفات
# ------------------------------
@app.route("/api/chat", methods=["POST"])
def chat_api():
    text = request.form.get("message", "")
    file = request.files.get("file")

    messages = [{"role": "system", "content": "أنت مساعد ذكي وودود يتحدث العربية."}]

    if text and not file:
        messages.append({"role": "user", "content": text})

    if file:
        file_bytes = file.read()
        mime = mimetypes.guess_type(file.filename)[0] or "application/octet-stream"
        b64 = base64.b64encode(file_bytes).decode()

        if "image" in mime:
            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": f"اسم الصورة: {file.filename}"},
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
                ]
            })
        else:
            messages.append({
                "role": "user",
                "content": f"تم رفع ملف: {file.filename} — الحجم: {len(file_bytes)} بايت"
            })

    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        reply = response.choices[0].message.content
    except Exception as e:
        reply = f"حدث خطأ: {e}"

    return jsonify({"reply": reply})

# ------------------------------
# تشغيل السيرفر وفتح المتصفح (محلي)
# ------------------------------
if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:5000")
    app.run(debug=False)
