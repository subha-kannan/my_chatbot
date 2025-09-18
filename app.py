from flask import Flask, request, jsonify
import requests
import pandas as pd

app = Flask(__name__)

# 🔑 API Keys
OPENWEATHER_KEY = "d38adc314af7b9a32ce624fdc440f344"

# 📂 Load Kaggle Crop Dataset
# Make sure you place crop_recommendation.csv in the same folder
crop_data = pd.read_csv("crop_recommendation.csv")

# =======================
# 📌 Webhook Route
# =======================
@app.route('/webhook', methods=['POST'])
def webhook():
    req = request.get_json()
    intent = req['queryResult']['intent']['displayName']

    if intent == "Weather Intent":
        city = req['queryResult']['parameters'].get('geo-city')
        return jsonify({"fulfillmentText": get_weather(city)})

    elif intent == "Translate Intent":
        text = req['queryResult']['parameters'].get('any')
        target_lang = req['queryResult']['parameters'].get('language')
        return jsonify({"fulfillmentText": translate_text(text, target_lang)})

    elif intent == "Crop Intent":
        params = req['queryResult']['parameters']
        n = int(params.get('N', 0))
        p = int(params.get('P', 0))
        k = int(params.get('K', 0))
        temp = float(params.get('temperature', 25))
        humidity = float(params.get('humidity', 50))
        ph = float(params.get('ph', 7))
        rainfall = float(params.get('rainfall', 100))
        result = recommend_crop(n, p, k, temp, humidity, ph, rainfall)
        return jsonify({"fulfillmentText": result})

    else:
        return jsonify({"fulfillmentText": "Sorry, I didn’t understand that."})

# =======================
# 🌦 Weather Function
# =======================
def get_weather(city):
    if not city:
        return "Please tell me the city."
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_KEY}&units=metric"
    res = requests.get(url).json()
    if res.get("main"):
        temp = res["main"]["temp"]
        desc = res["weather"][0]["description"]
        return f"The weather in {city} is {desc} with {temp}°C."
    return "Sorry, I couldn’t fetch weather now."

# =======================
# 🌍 Translation Function
# =======================
def translate_text(text, target):
    if not text or not target:
        return "Please provide text and target language."
    url = "https://libretranslate.de/translate"
    payload = {"q": text, "source": "en", "target": target, "format": "text"}
    res = requests.post(url, json=payload).json()
    return res.get("translatedText", "Translation failed")

# =======================
# 🌱 Crop Recommendation
# =======================
def recommend_crop(n, p, k, temp, humidity, ph, rainfall):
    filtered = crop_data[
        (crop_data['N'].between(n-10, n+10)) &
        (crop_data['P'].between(p-10, p+10)) &
        (crop_data['K'].between(k-10, k+10)) &
        (crop_data['temperature'].between(temp-5, temp+5)) &
        (crop_data['humidity'].between(humidity-10, humidity+10)) &
        (crop_data['ph'].between(ph-1, ph+1)) &
        (crop_data['rainfall'].between(rainfall-20, rainfall+20))
    ]
    if not filtered.empty:
        crops = filtered['label'].unique()
        return f"Recommended crops: {', '.join(crops[:3])}"
    return "No suitable crop found for the given conditions."

# =======================
# 🚀 Run Flask
# =======================
if __name__ == "__main__":
    app.run(port=5000, debug=True)
