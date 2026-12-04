TELEGRAM_TOKEN = "9089550200:AAH4s5JnjXbKvxKTlG9hPXY3WShZxOnX4OI" # Токен, который прислал BotFather
TELEGRAM_CHAT_ID = "949497612" # ID, который прислал userinfobot


from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime
import json, os
import requests

app = Flask(__name__)
app.secret_key = "love-quest-secret-2024"  # поменяй на что-то своё
TELEGRAM_TOKEN = "9089550200:AAH4s5JnjXbKvxKTlG9hPXY3WShZxOnX4OI"
TELEGRAM_CHAT_ID = "949497612"

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"}
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print("Ошибка отправки в ТГ:", e)

# ---- НАСТРОЙКИ ----
# Варианты дат для свидания (можно поменять)
DATE_OPTIONS = [
    {"id": "1", "label": "Пятница, 19:00"},
    {"id": "2", "label": "Суббота, 18:00"},
    {"id": "3", "label": "Воскресенье, 17:00"},
]

# Шаги квеста: фото + фраза
STEPS = [
    {
        "type": "input",
        "img": "photo1.jpg",
        "text": "Прежде чем мы начнем... Я хочу проверить твою интуицию. Какое слово я зашифровал? Подсказка: это то, что я чувствую, когда вижу твое сообщение. 7 букв, начинается на 'Т'.",
        "answer": "теплота",
        "error": "Хм, не совсем. Подумай, что чувствуешь, когда пьешь горячий чай в холодный вечер. (7 букв, на 'Т')"
    },
    {
        "type": "choice",
        "img": "photo2.jpg",
        "text": "Отлично! А теперь представь наш идеальный вечер. Что бы ты выбрала?",
        "options": [
            {"label": "Уютный вечер с вином и разговорами 🍷", "value": "wine"},
            {"label": "Прогулка под звездами и горячий чай ☕", "value": "stars"}
        ]
    },
    {
        "type": "click",
        "img": "cat1.png",
        "text": "Этот котик спрятал для тебя подарок. Найди его и нажми на него! 👆",
        "click_x": 40,
        "click_y": 60,
        "success_text": "Ты нашла сердечко! 💖 Оно твое."
    },
    {
        "type": "drag",
        "img": "",
        "text": "Расстояние — это ерунда. Вот я, а вот ты. Просто перетащи это сердечко в конверт, чтобы отправить его мне.",
    },
    # --- НОВЫЕ ШАГИ ---
    {
        "type": "runaway",
        "img": "photo3.jpg", # Поставь какую-нибудь картинку (например, абстракцию или сердечки)
        "text": "Ты конечно очень милая и безумно красивая, а я жук, поэтому испытание на ловкость! Попробуй поймать мое сердечко. Оно очень стеснительное и будет убегать от курсора. 👀",
    },
    {
        "type": "input",
        "img": "pexels-mehmetaytemiz-18044607.jpg",
        "text": "Ты поймала его! 🎉 А теперь скажи, какое твое самое любимое блюдо или десерт? (Мне нужно знать, что заказать нам на свидание 😉)",
        "answer": "", # Пустая строка значит, что правильного ответа нет, принимаем любой
        "error": "Ой, кажется, ты ничего не написала! Попробуй еще раз."
    },
    # --- ФИНАЛЬНЫЙ ШАГ ---
    {
        "type": "datetime_input",
        "img": "white-cute-cat-hearts.gif",
        "text": "Ты справилась со всеми испытаниями! Напиши, когда тебе удобно созвониться (дату и время), и куда мне можно отправить для нас ужин и вино.",
    }
]

# ---- МАРШРУТЫ ----

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/step/<int:step_id>", methods=["GET", "POST"])
def step(step_id):
    if step_id < 0 or step_id >= len(STEPS):
        return redirect(url_for("meeting"))

    current_step = STEPS[step_id]
    error_msg = None

    if request.method == "POST":
        if current_step["type"] == "input":
            user_answer = request.form.get("user_input", "").strip().lower()
            if current_step.get("answer") == "" or user_answer == current_step.get("answer"):
                if current_step.get("answer") == "":
                    send_telegram_message(f"🍔 <b>Она выбрала еду:</b>\n{user_answer}")
                return redirect(url_for("step", step_id=step_id + 1))
            else:
                error_msg = current_step.get("error", "Попробуй еще раз!")


        elif current_step["type"] == "datetime_input":

            date_val = request.form.get("meet_date", "")

            time_val = request.form.get("meet_time", "")

            address_val = request.form.get("meet_address", "").strip()

            # Отправляем всё тебе в Telegram

            message = f"📅 <b>Она выбрала время:</b>\nДата: {date_val}\nВремя: {time_val}\n\n📍 <b>Адрес доставки:</b>\n{address_val}"

            send_telegram_message(message)

            # Сохраняем в сессию для финального экрана

            session["chosen_date"] = f"{date_val} в {time_val}"

            return redirect(url_for("meeting"))

        else:
            return redirect(url_for("step", step_id=step_id + 1))

    return render_template("step.html", step=current_step, step_id=step_id, total=len(STEPS), error=error_msg)

@app.route("/final", methods=["GET", "POST"])
def final():
    if request.method == "POST":
        chosen_date = request.form.get("date")
        address = request.form.get("address", "").strip()
        session["chosen_date"] = chosen_date
        session["address"] = address
        # Сохраняем в файл (просто для тебя, чтобы ты увидел ответ)
        with open("answers.json", "a", encoding="utf-8") as f:
            f.write(json.dumps({"date": chosen_date, "address": address, "time": str(datetime.now())}, ensure_ascii=False) + "\n")
        return redirect(url_for("meeting"))

    return render_template("final.html", dates=DATE_OPTIONS)


@app.route("/meeting")
def meeting():
    chosen = session.get("chosen_date", "")
    # Здесь можно задать реальную дату/время, когда ссылка станет активной.
    # Пока просто показываем кнопку, которая "активируется" по времени.
    # Простая версия: ссылка всегда видна, но с текстом "Откроется в ..."
    return render_template("meeting.html", chosen=chosen)


if __name__ == "__main__":
    app.run(debug=True)