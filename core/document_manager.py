"""
文档管理器 - 支持加密和删除
"""
import os
from docx import Document
from cryptography.fernet import Fernet
import base64
import hashlib

class DocumentManager:
    def __init__(self):
        self.documents = []
        self.encryption_key = self._get_encryption_key()
        self.cipher = Fernet(self.encryption_key)

    def _get_encryption_key(self):
        """生成加密密钥"""
        key = hashlib.sha256(b"ZhiSou_Secret_Key_2026").digest()
        return base64.urlsafe_b64encode(key)

    def encrypt_content(self, content):
        """加密文档内容"""
        return self.cipher.encrypt(content.encode()).decode()

    def decrypt_content(self, encrypted_content):
        """解密文档内容"""
        return self.cipher.decrypt(encrypted_content.encode()).decode()

    def add_documents(self, file_paths, tags=None):
        count = 0
        for path in file_paths:
            try:
                content = self.extract_content(path)
                if content:
                    encrypted_content = self.encrypt_content(content)
                    self.documents.append({
                        'id': len(self.documents),
                        'filename': os.path.basename(path),
                        'path': path,
                        'content': encrypted_content,
                        'encrypted': True,
                        'tags': tags or []
                    })
                    count += 1
            except Exception as e:
                print(f"读取文档失败 {path}: {e}")
        return count

    def get_document_content(self, doc):
        """获取文档内容（自动解密）"""
        if doc.get('encrypted'):
            return self.decrypt_content(doc['content'])
        return doc['content']

    def extract_content(self, file_path):
        if file_path.endswith('.docx'):
            doc = Document(file_path)
            return '\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
        elif file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        return ""

    def delete_document(self, doc_id):
        """删除文档"""
        self.documents = [doc for doc in self.documents if doc['id'] != doc_id]
        return True

    def add_tag(self, doc_id, tag):
        """添加标签"""
        for doc in self.documents:
            if doc['id'] == doc_id:
                if 'tags' not in doc:
                    doc['tags'] = []
                if tag not in doc['tags']:
                    doc['tags'].append(tag)
                return True
        return False

    def filter_by_tags(self, tags):
        """按标签过滤文档"""
        if not tags:
            return self.documents
        return [doc for doc in self.documents if any(t in doc.get('tags', []) for t in tags)]

    def get_document_count(self):
        return len(self.documents)

