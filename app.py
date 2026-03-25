import os
import base64
import io
import requests
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
from PIL import Image

app = Flask(__name__)

API_KEY_GEMINI = "AIzaSyArdJtBKxA0cSIYOU66GS3WUV-JVGuajP"
API_KEY_WEATHER = "580a5fc36e9c96df82ad00278f003b2c"

genai.configure(api_key=API_KEY_GEMINI)
model = genai.GenerativeModel(model_name="gemini-1.5-flash")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_weather', methods=['POST'])
def get_weather():
    try:
        coords = request.get_json()
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={coords['lat']}&lon={coords['lon']}&appid={API_KEY_WEATHER}&units=metric"
        res = requests.get(url).json()
        return jsonify({"city": res['name'], "temp": round(res['main']['temp']), "desc": res['weather'][0]['description']})
    except:
        return jsonify({"error": "Error"})

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.get_json()
        image_b64 = data.get('image')
        user_text = data.get('text', '')

        if image_b64:
            img_data = base64.b64decode(image_b64.split(",")[1])
            img = Image.open(io.BytesIO(img_data))
            response = model.generate_content([user_text if user_text else "Analyze", img])
            return jsonify({"result": response.text})
        else:
            response = model.generate_content(user_text)
            return jsonify({"result": response.text})
    except:
        return jsonify({"result": "Error"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)