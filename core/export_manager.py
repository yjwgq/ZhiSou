"""
导出管理器
"""
from docx import Document
from docx.shared import Pt, RGBColor
from datetime import datetime

class ExportManager:
    def export_results_to_word(self, results, query, filename):
        """导出检索结果到Word"""
        doc = Document()
        
        # 标题
        title = doc.add_heading('智搜检索结果报告', 0)
        title.alignment = 1
        
        # 基本信息
        doc.add_paragraph(f"检索关键词: {query}")
        doc.add_paragraph(f"结果数量: {len(results)}")
        doc.add_paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        doc.add_paragraph()
        
        # 结果列表
        for i, result in enumerate(results, 1):
            doc.add_heading(f"{i}. {result['filename']}", 2)
            doc.add_paragraph(f"位置: {result['position']}")
            doc.add_paragraph(f"相似度: {result['score']:.2%}")
            p = doc.add_paragraph(result['paragraph'])
            p.paragraph_format.left_indent = Pt(20)
            doc.add_paragraph()
            
        doc.save(filename)
        
    def export_summary_to_word(self, doc_name, content, summary, filename):
        """导出摘要到Word"""
        doc = Document()
        
        title = doc.add_heading('文档摘要报告', 0)
        title.alignment = 1
        
        doc.add_paragraph(f"文档名称: {doc_name}")
        doc.add_paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        doc.add_paragraph()
        
        doc.add_heading('AI摘要', 1)
        doc.add_paragraph(summary)
        doc.add_paragraph()
        
        doc.add_heading('完整内容', 1)
        doc.add_paragraph(content)
        
        doc.save(filename)

