#!/usr/bin/env python3
"""Surprises Telegram bot - polling, stdlib only.
Token is read from TELEGRAM_BOT_TOKEN env var, never hardcoded.
"""
import json, os, time, urllib.request, urllib.parse

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
if not TOKEN:
    raise SystemExit("TELEGRAM_BOT_TOKEN not set")
BASE = f"https://api.telegram.org/bot{TOKEN}"
ORDERS_FILE = os.path.join(os.path.dirname(__file__), "orders.jsonl")

WORK_LINKS = (
    "🎨 <b>شوف شغلنا</b>\n"
    "\n"
    "جرب النماذج بنفسك، واضغط على أي لينك:\n"
    "\n"
    "🏠 <b>الصفحة الرئيسية</b>\n"
    "https://surprises0.github.io/surprise-pages/\n"
    "\n"
    "🎂 <b>عيد ميلاد</b>\n"
    "https://surprises0.github.io/surprise-pages/birthday/\n"
    "\n"
    "💌 <b>ذكرى حب</b>\n"
    "https://surprises0.github.io/surprise-pages/anniversary/\n"
    "\n"
    "🕊️ <b>اعتذار / صلح</b>\n"
    "بيتنفذ بالطلب — اطلب صفحتك من /order"
)
PRICES = (
    "💰 <b>الأسعار والباقات</b>\n"
    "\n"
    "🌸 <b>الأساسية — 150 جنيه</b>\n"
    "▸ مقدم: 75 جنيه\n"
    "▸ تصميم جاهز + موسيقى\n"
    "▸ تسليم خلال 24 ساعة\n"
    "▸ تعديل واحد\n"
    "\n"
    "✨ <b>المميزة — 300 جنيه</b> ⭐ الأكثر طلباً\n"
    "▸ مقدم: 150 جنيه\n"
    "▸ ألوان وصور ورسالة مخصصة\n"
    "▸ تسليم خلال 24 ساعة\n"
    "▸ تعديلين\n"
    "\n"
    "👑 <b>VIP مستعجل — 500 جنيه</b>\n"
    "▸ مقدم: 250 جنيه\n"
    "▸ تسليم خلال 3 - 6 ساعات\n"
    "▸ فيديو للصفحة\n"
    "▸ تعديلات مفتوحة"
)
TERMS = (
    "📋 <b>الشروط</b>\n"
    "\n"
    "1️⃣ الدفع 50% مقدم\n"
    "فودافون كاش أو إنستا باي قبل الشغل، والباقي قبل التسليم.\n"
    "\n"
    "2️⃣ تأكيد التحويل\n"
    "الشغل يبدأ بعد ما تبعت صورة التحويل.\n"
    "\n"
    "3️⃣ التسليم\n"
    "لينك + QR كود خاص بيك.\n"
    "\n"
    "4️⃣ التعديلات\n"
    "بعدّد الباقة اللي اخترتها، والزيادة بتتحسب لوحدها.\n"
    "\n"
    "5️⃣ الخصوصية\n"
    "لينك كل عميل خاص بيه ومحدش بيشوفه غيره."
)
WELCOME = (
    "❤️ <b>أهلاً بيك في Surprises</b>\n"
    "\n"
    "🎁 بنعمل صفحات رومانسية مخصصة:\n"
    "🎂 عيد ميلاد\n"
    "🕊️ صلح واعتذار\n"
    "💌 ذكرى حب\n"
    "\n"
    "اختار من القايمة:\n"
    "\n"
    "🎨 /work — شوف شغلنا\n"
    "💰 /prices — الأسعار والباقات\n"
    "📋 /terms — الشروط\n"
    "📝 /order — اطلب صفحتك"
)

# simple per-chat order state: chat_id -> {"step":..., "data":{}}
states = {}

def api(method, data):
    req = urllib.request.Request(
        BASE + "/" + method,
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def send(chat_id, text):
    api("sendMessage", {"chat_id": chat_id, "text": text, "parse_mode": "HTML", "disable_web_page_preview": True})

def handle_order_step(chat_id, text):
    st = states.get(chat_id)
    if not st:
        states[chat_id] = {"step": "occasion", "data": {}}
        send(chat_id, "📝 <b>نبدأ الطلب</b>\n\n🎉 المناسبة إيه؟\nاكتب: عيد ميلاد / صلح / ذكرى / مناسبة تانية")
        return
    step = st["step"]
    d = st["data"]
    if step == "occasion":
        d["occasion"] = text
        st["step"] = "name"
        send(chat_id, "💖 اسم اللي هتوصله الصفحة إيه؟")
    elif step == "name":
        d["name"] = text
        st["step"] = "message"
        send(chat_id, "💌 اكتب الرسالة اللي عايز تقولهالها")
    elif step == "message":
        d["message"] = text
        st["step"] = "package"
        send(chat_id, "💰 اختار الباقة:\nاكتب 150 أو 300 أو 500")
    elif step == "package":
        d["package"] = text
        st["step"] = "phone"
        send(chat_id, "📱 رقم موبايلك / واتساب إيه؟")
    elif step == "phone":
        d["phone"] = text
        # save order
        d["chat_id"] = chat_id
        with open(ORDERS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
        states.pop(chat_id, None)
        summary = (
            "✅ <b>تم استلام طلبك</b>\n"
            "\n"
            f"🎉 <b>المناسبة:</b> {d['occasion']}\n"
            f"💖 <b>الاسم:</b> {d['name']}\n"
            f"💌 <b>الرسالة:</b> {d['message']}\n"
            f"💰 <b>الباقة:</b> {d['package']} جنيه\n"
            f"📱 <b>الموبايل:</b> {d['phone']}\n"
            "\n"
            "💳 هنبلغك بطريقة الدفع\n"
            "50% مقدم فودافون كاش / إنستا باي\n"
            "ونبدأ الشغل بعد تأكيد التحويل."
        )
        send(chat_id, summary)

def handle_update(upd):
    msg = upd.get("message") or {}
    chat = msg.get("chat", {})
    chat_id = chat.get("id")
    text = (msg.get("text") or "").strip()
    if not chat_id or not text:
        return
    if text.startswith("/start"):
        states.pop(chat_id, None)
        send(chat_id, WELCOME)
    elif text.startswith("/work"):
        send(chat_id, WORK_LINKS)
    elif text.startswith("/prices"):
        send(chat_id, PRICES)
    elif text.startswith("/terms"):
        send(chat_id, TERMS)
    elif text.startswith("/order"):
        states.pop(chat_id, None)
        handle_order_step(chat_id, text)
    elif chat_id in states:
        handle_order_step(chat_id, text)
    else:
        send(chat_id, "اختار من القايمة:\n\n🎨 /work — شوف شغلنا\n💰 /prices — الأسعار\n📋 /terms — الشروط\n📝 /order — اطلب صفحتك")

def main():
    print("Surprises bot polling started", flush=True)
    offset = None
    while True:
        try:
            params = {"timeout": 30}
            if offset:
                params["offset"] = offset
            url = BASE + "/getUpdates?" + urllib.parse.urlencode(params)
            with urllib.request.urlopen(url, timeout=40) as r:
                data = json.load(r)
            for upd in data.get("result", []):
                offset = upd["update_id"] + 1
                handle_update(upd)
        except Exception as e:
            print("poll error:", e, flush=True)
            time.sleep(5)

if __name__ == "__main__":
    main()
