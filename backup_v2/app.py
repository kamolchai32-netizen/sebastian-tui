import os
import requests
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__)

# แก้ไข Path ให้ชี้ไปที่โฟลเดอร์ปัจจุบันแบบแม่นยำ
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'dashboard.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message')
    full_prompt = f"ตอบคำถามเป็นภาษาไทยเท่านั้น: {user_input}"
    try:
        response = requests.post("http://localhost:11434/api/generate", json={
            "model": "llama3.2:3b",
            "prompt": full_prompt,
            "stream": False
        })
        ai_response = response.json().get('response', 'เกิดข้อผิดพลาด')
    except Exception as e:
        ai_response = f"Ollama Error: {str(e)}"
    return jsonify({'response': ai_response})

if __name__ == '__main__':
    # รันโดยไม่ใช้ socketio ชั่วคราวเพื่อเทสว่า Flask โหลดไฟล์ได้ปกติไหม
    app.run(port=8787, debug=True)
