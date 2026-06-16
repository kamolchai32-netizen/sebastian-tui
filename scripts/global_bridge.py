
import os
import datetime
import sys

# บันทึกงานเข้า Obsidian Kanban
def log_to_obsidian(source, message):
    kanban_path = 'D:/MyVault/Sebastian/Kanban.md'
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    entry = f'\n- [ ] {timestamp} | {source.upper()}: {message}'
    
    try:
        if not os.path.exists('D:/MyVault/Sebastian/'):
            os.makedirs('D:/MyVault/Sebastian/')
        with open(kanban_path, 'a', encoding='utf-8') as f:
            f.write(entry)
        return True
    except Exception as e:
        print(f"Error logging to obsidian: {e}")
        return False

if __name__ == "__main__":
    # การทดสอบการบันทึก (QC Test)
    source = sys.argv[1] if len(sys.argv) > 1 else "TEST"
    msg = sys.argv[2] if len(sys.argv) > 2 else "Test message"
    
    if log_to_obsidian(source, msg):
        print("QC_PASSED")
    else:
        print("QC_FAILED")
