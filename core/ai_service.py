"""
AI服务 - DeepSeek API集成
"""
import requests
import json

class AIService:
    def __init__(self, api_key=""):
        self.api_key = api_key or "sk-your-api-key-here"
        self.base_url = "https://api.deepseek.com/v1"
        
    def get_embedding(self, text):
        """获取文本向量"""
        try:
            response = requests.post(
                f"{self.base_url}/embeddings",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "input": text
                },
                timeout=10
            )
            if response.status_code == 200:
                return response.json()['data'][0]['embedding']
        except:
            pass
        return None
        
    def semantic_search(self, query, paragraphs):
        """语义检索"""
        query_emb = self.get_embedding(query)
        if not query_emb:
            return []
            
        results = []
        for para_info in paragraphs:
            para_emb = self.get_embedding(para_info['text'])
            if para_emb:
                score = self._cosine_similarity(query_emb, para_emb)
                results.append({**para_info, 'score': score})
                
        results.sort(key=lambda x: x['score'], reverse=True)
        return results
        
    def generate_summary(self, content):
        """AI生成摘要"""
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": "你是一个专业的文档摘要助手，请用简洁的语言总结文档核心内容。"},
                        {"role": "user", "content": f"请为以下文档生成200字以内的摘要：\n\n{content[:3000]}"}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 500
                },
                timeout=30
            )
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
        except Exception as e:
            return f"AI摘要生成失败: {str(e)}"
        return "摘要生成失败"
        
    def _cosine_similarity(self, vec1, vec2):
        """计算余弦相似度"""
        import math
        dot = sum(a*b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a*a for a in vec1))
        norm2 = math.sqrt(sum(b*b for b in vec2))
        return dot / (norm1 * norm2) if norm1 and norm2 else 0

