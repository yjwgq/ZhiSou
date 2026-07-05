"""
搜索引擎核心 - AI增强的混合检索算法
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import jieba
import re
from core.ai_service import AIService

class SearchEngine:
    def __init__(self, use_ai=False, api_key=""):
        self.vectorizer = TfidfVectorizer(tokenizer=lambda x: jieba.lcut(x))
        self.use_ai = use_ai
        self.ai_service = AIService(api_key) if use_ai else None

    def split_into_paragraphs(self, content):
        """将文档分割成段落"""
        paragraphs = re.split(r'[。\n]+', content)
        return [(p.strip(), i) for i, p in enumerate(paragraphs) if len(p.strip()) > 10]

    def search(self, query, documents, top_k=20):
        """混合检索：TF-IDF + AI语义"""
        if not documents:
            return []

        from core.document_manager import DocumentManager
        dm = DocumentManager()

        # 构建段落索引
        all_paragraphs = []
        paragraph_info = []

        for doc in documents:
            content = dm.get_document_content(doc)
            paragraphs = self.split_into_paragraphs(content)
            for para_text, para_idx in paragraphs:
                all_paragraphs.append(para_text)
                paragraph_info.append({
                    'doc': doc,
                    'para_text': para_text,
                    'para_index': para_idx,
                    'para_position': f"第{para_idx + 1}段",
                    'full_content': content
                })

        if not all_paragraphs:
            return []

        try:
            # TF-IDF检索
            corpus = all_paragraphs + [query]
            tfidf_matrix = self.vectorizer.fit_transform(corpus)
            query_vec = tfidf_matrix[-1]
            para_vecs = tfidf_matrix[:-1]
            tfidf_scores = cosine_similarity(query_vec, para_vecs)[0]

            # AI语义检索（如果启用）
            if self.use_ai and self.ai_service:
                ai_results = self.ai_service.semantic_search(
                    query,
                    [{'text': p, 'index': i} for i, p in enumerate(all_paragraphs)]
                )
                ai_scores = {r['index']: r['score'] for r in ai_results}
            else:
                ai_scores = {}

            # 混合评分
            results = []
            for i, tfidf_score in enumerate(tfidf_scores):
                ai_score = ai_scores.get(i, 0)
                final_score = 0.6 * tfidf_score + 0.4 * ai_score if ai_score else tfidf_score

                if final_score > 0.05:
                    info = paragraph_info[i]
                    results.append({
                        'doc_id': info['doc']['id'],
                        'filename': info['doc']['filename'],
                        'filepath': info['doc']['path'],
                        'paragraph': info['para_text'],
                        'position': info['para_position'],
                        'para_index': info['para_index'],
                        'score': final_score,
                        'full_content': info['full_content']
                    })

            results.sort(key=lambda x: x['score'], reverse=True)
            return results[:top_k]
        except Exception as e:
            print(f"检索错误: {e}")
            return []

    def generate_summary(self, content, max_length=300):
        """AI生成摘要（支持降级到本地算法）"""
        if self.use_ai and self.ai_service:
            summary = self.ai_service.generate_summary(content)
            if "失败" not in summary:
                return summary

        # 降级：本地摘要算法
        sentences = content.split('。')
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        if not sentences:
            return "无法生成摘要"
        summary = '。'.join(sentences[:3])
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        return summary + "。"

