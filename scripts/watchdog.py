import requests
import time

def check_system():
    try:
        r = requests.get('http://localhost:8787/api/health', timeout=5)
        if r.status_code != 200:
            raise Exception('Web UI Down')
    except Exception as e:
        token = '8819154154:AAFMIFaY__o1CSjA6k2_UVcMDMaqwrGQhyU'
        requests.post(f'https://api.telegram.org/bot{token}/sendMessage', 
                      json={'chat_id': '1472534334', 'text': f'⚠️ Sebastian Alert: {e}'})

if __name__ == '__main__':
    check_system()