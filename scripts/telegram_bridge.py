
import os
import datetime

# เชื่อมต่อ Telegram เข้ากับ Obsidian
def sync_to_kanban(message_content):
    kanban_path = 'D:/MyVault/Sebastian/Kanban.md'
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    entry = f'\n- [ ] {timestamp} | Telegram: {message_content}'
    
    try:
        if not os.path.exists('D:/MyVault/Sebastian/'):
            os.makedirs('D:/MyVault/Sebastian/')
        with open(kanban_path, 'a', encoding='utf-8') as f:
            f.write(entry)
        return True, 'บันทึกลง Kanban สำเร็จ'
    except Exception as e:
        return False, str(e)
