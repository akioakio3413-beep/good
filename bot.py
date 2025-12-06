import os
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.models import MessageEvent, TextMessage, TextSendMessage
import requests
from googletrans import Translator  # 自動翻訳用

app = Flask(__name__)

LINE_CHANNEL_ACCESS_TOKEN = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN")
LINE_CHANNEL_SECRET = os.environ.get("LINE_CHANNEL_SECRET")
OPENWEATHER_API_KEY = os.environ.get("OPENWEATHER_API_KEY")

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

translator = Translator()

def get_weather(city_name):
    # 自動で英語に翻訳
    city_en = translator.translate(city_name, dest='en').text
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city_en}&appid={OPENWEATHER_API_KEY}&units=metric&lang=ja"
    res = requests.get(url)
    if res.status_code != 200:
        return None
    data = res.json()
    weather = data['weather'][0]['description']
    temp = data['main']['temp']
    return f"{city_name}の天気は{weather}、気温は{temp}℃です。"

@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)

    try:
        handler.handle(body, signature)
    except:
        abort(400)
    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    city_name = event.message.text.strip()
    weather_info = get_weather(city_name)
    if weather_info:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=weather_info))
    else:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=f"{city_name}の天気を取得できませんでした。"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
