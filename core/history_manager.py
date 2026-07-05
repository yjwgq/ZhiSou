"""
历史记录管理
"""
import json
import os
from datetime import datetime

class HistoryManager:
    def __init__(self):
        self.history_file = "search_history.json"
        self.history = self.load_history()
        
    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return []
        
    def save_history(self):
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history[-50:], f, ensure_ascii=False, indent=2)
            
    def add_search(self, query, result_count):
        self.history.append({
            'query': query,
            'result_count': result_count,
            'time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        self.save_history()
        
    def get_recent(self, limit=10):
        return self.history[-limit:][::-1]
        
    def clear(self):
        self.history = []
        self.save_history()

