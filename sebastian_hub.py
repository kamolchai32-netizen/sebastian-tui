import chainlit as cl
import requests
import subprocess
import os

# Tenebris State Configuration
CITY_STATE = {
    "fog_level": 80,  # 0-100
    "resources": {"steel": 10, "gold": 0},
    "population": 50
}

@cl.on_chat_start
async def start():
    await cl.Message(content="🏰 ยินดีต้อนรับสู่ 'เขตชายแดนสิรินธรทมิฬ' (The Sirin Frontier)\n\nบารอนผู้ถูกเนรเทศ โลกแห่งเธเนบริสกำลังรอคำสั่งของคุณ... หมอกมลทินกำลังหนาตัวขึ้น\n\nสถานะเมือง: หมอกระดับ {CITY_STATE['fog_level']}%\nพิมพ์ /help เพื่อดูคำสั่งบริหารเมือง").send()

@cl.on_message
async def main(message: cl.Message):
    cmd = message.content
    
    if cmd.startswith("/help"):
        await cl.Message(content="คำสั่งบริหารเมือง:\n/fog - เช็คหมอกมลทิน\n/build <name> - สั่ง Nova สร้างสิ่งก่อสร้าง\n/run <cmd> - สั่งงานกลไก\n/kanban - ตารางงานสภา").send()
    
    elif cmd.startswith("/fog"):
        await cl.Message(content=f"🌫️ หมอกมลทินปกคลุม {CITY_STATE['fog_level']}% ของพื้นที่\nAria กำลังเร่งชำระล้าง...").send()
    
    elif cmd.startswith("/build"):
        await cl.Message(content=f"🔨 Nova และ Arthur ได้รับคำสั่งสร้าง: {cmd.replace('/build ', '')}\nใช้เหล็กไหลทมิฬไป 10 หน่วย").send()

    elif cmd.startswith("/run"):
        cmd_run = cmd.replace("/run ", "")
        result = subprocess.run(cmd_run, shell=True, capture_output=True, text=True)
        await cl.Message(content=f"⚙️ กลไกเธเนบริสตอบสนอง:\n{result.stdout}").send()
    
    else:
        # Default Chat
        resp = requests.post("http://localhost:11434/api/generate", json={
            "model": "llama3.2:3b",
            "prompt": f"ในโลกเธเนบริส ตอบในฐานะบัตเลอร์เซบาสเตียน: {cmd}",
            "stream": False
        })
        ai = resp.json().get('response', '...')
        await cl.Message(content=f"🧠 Sebastian: {ai}").send()
