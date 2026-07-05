"""
主窗口界面 - 现代化设计
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLineEdit, QPushButton, QListWidget, QTextEdit,
                             QLabel, QMessageBox, QFileDialog, QFrame, QListWidgetItem,
                             QDialog, QCheckBox, QComboBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor, QTextCharFormat, QTextCursor
from core.search_engine import SearchEngine
from core.document_manager import DocumentManager
from core.history_manager import HistoryManager
from core.export_manager import ExportManager
from datetime import datetime

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.use_ai = False
        self.api_key = ""
        self.search_engine = SearchEngine(use_ai=self.use_ai, api_key=self.api_key)
        self.doc_manager = DocumentManager()
        self.history_manager = HistoryManager()
        self.export_manager = ExportManager()
        self.search_results = []
        self.current_doc = None
        self.current_tags = []
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("智搜 - 智能文档检索管理系统")
        self.setGeometry(100, 100, 1200, 800)

        # 设置整体样式
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f5f7fa, stop:1 #e8ecf1);
            }
            QLabel {
                color: #2c3e50;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #764ba2, stop:1 #667eea);
            }
            QLineEdit {
                border: 2px solid #dfe6e9;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                background: white;
            }
            QLineEdit:focus {
                border: 2px solid #667eea;
            }
            QListWidget {
                border: 2px solid #dfe6e9;
                border-radius: 8px;
                background: white;
                padding: 5px;
            }
            QTextEdit {
                border: 2px solid #dfe6e9;
                border-radius: 8px;
                background: white;
                padding: 10px;
                font-size: 13px;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # 标题栏
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 12px;
                padding: 20px;
            }
        """)
        header_layout = QVBoxLayout(header)

        title = QLabel("智搜")
        title.setFont(QFont("Microsoft YaHei", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)

        subtitle = QLabel("智能文档检索管理系统")
        subtitle.setFont(QFont("Microsoft YaHei", 14))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.9);")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(subtitle)

        layout.addWidget(header)

        # 文档管理区
        doc_frame = QFrame()
        doc_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        doc_layout = QHBoxLayout(doc_frame)

        self.upload_btn = QPushButton("📁 上传文档")
        self.upload_btn.setMinimumHeight(45)
        self.upload_btn.clicked.connect(self.upload_documents)
        doc_layout.addWidget(self.upload_btn)

        self.manage_btn = QPushButton("📋 管理文档")
        self.manage_btn.setMinimumHeight(45)
        self.manage_btn.clicked.connect(self.manage_documents)
        doc_layout.addWidget(self.manage_btn)

        self.history_btn = QPushButton("📜 历史记录")
        self.history_btn.setMinimumHeight(45)
        self.history_btn.clicked.connect(self.show_history)
        doc_layout.addWidget(self.history_btn)

        self.ai_settings_btn = QPushButton("🤖 AI设置")
        self.ai_settings_btn.setMinimumHeight(45)
        self.ai_settings_btn.clicked.connect(self.show_ai_settings)
        doc_layout.addWidget(self.ai_settings_btn)

        self.doc_count_label = QLabel("已加载文档: 0 | 🔒 已加密")
        self.doc_count_label.setFont(QFont("Microsoft YaHei", 12))
        self.doc_count_label.setStyleSheet("color: #636e72; padding: 10px;")
        doc_layout.addWidget(self.doc_count_label)
        doc_layout.addStretch()
        layout.addWidget(doc_frame)

        # 搜索区
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        search_layout = QVBoxLayout(search_frame)

        # 标签过滤
        tag_layout = QHBoxLayout()
        tag_layout.addWidget(QLabel("🏷️ 标签过滤:"))
        self.tag_combo = QComboBox()
        self.tag_combo.addItem("全部")
        self.tag_combo.currentTextChanged.connect(self.on_tag_changed)
        tag_layout.addWidget(self.tag_combo)
        tag_layout.addStretch()
        search_layout.addLayout(tag_layout)

        # 搜索输入
        input_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 输入文档内容进行检索...")
        self.search_input.setMinimumHeight(45)
        self.search_input.setFont(QFont("Microsoft YaHei", 12))
        self.search_input.returnPressed.connect(self.perform_search)
        input_layout.addWidget(self.search_input, 4)

        self.search_btn = QPushButton("🔍 检索")
        self.search_btn.setMinimumHeight(45)
        self.search_btn.setMinimumWidth(120)
        self.search_btn.clicked.connect(self.perform_search)
        input_layout.addWidget(self.search_btn)
        search_layout.addLayout(input_layout)
        layout.addWidget(search_frame)

        # 结果区
        results_layout = QHBoxLayout()
        results_layout.setSpacing(15)

        # 左侧：检索结果列表
        left_frame = QFrame()
        left_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        left_layout = QVBoxLayout(left_frame)

        result_header = QHBoxLayout()
        results_label = QLabel("📋 检索结果")
        results_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        results_label.setStyleSheet("color: #2c3e50; padding: 5px;")
        result_header.addWidget(results_label)
        result_header.addStretch()

        self.export_btn = QPushButton("📤 导出")
        self.export_btn.setMinimumHeight(35)
        self.export_btn.clicked.connect(self.export_results)
        result_header.addWidget(self.export_btn)
        left_layout.addLayout(result_header)

        self.results_list = QListWidget()
        self.results_list.setFont(QFont("Microsoft YaHei", 11))
        self.results_list.setStyleSheet("""
            QListWidget {
                border: none;
                background: #f8f9fa;
                border-radius: 8px;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #e9ecef;
                border-radius: 5px;
                margin: 2px;
            }
            QListWidget::item:hover {
                background: #e3f2fd;
            }
            QListWidget::item:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
            }
        """)
        self.results_list.itemClicked.connect(self.show_document_content)
        left_layout.addWidget(self.results_list)
        results_layout.addWidget(left_frame, 2)

        # 右侧：文档内容和摘要
        right_frame = QFrame()
        right_frame.setStyleSheet("""
            QFrame {
                background: white;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        right_layout = QVBoxLayout(right_frame)

        content_label = QLabel("📄 文档内容")
        content_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        content_label.setStyleSheet("color: #2c3e50; padding: 5px;")
        right_layout.addWidget(content_label)

        self.content_display = QTextEdit()
        self.content_display.setReadOnly(True)
        self.content_display.setFont(QFont("Microsoft YaHei", 11))
        right_layout.addWidget(self.content_display, 3)

        self.summary_btn = QPushButton("✨ 生成AI摘要")
        self.summary_btn.setMinimumHeight(45)
        self.summary_btn.clicked.connect(self.generate_summary)
        right_layout.addWidget(self.summary_btn)

        summary_label = QLabel("📝 AI摘要")
        summary_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        summary_label.setStyleSheet("color: #2c3e50; padding: 5px;")
        right_layout.addWidget(summary_label)

        self.summary_display = QTextEdit()
        self.summary_display.setReadOnly(True)
        self.summary_display.setFont(QFont("Microsoft YaHei", 11))
        self.summary_display.setStyleSheet("""
            QTextEdit {
                background: #f8f9fa;
            }
        """)
        right_layout.addWidget(self.summary_display, 2)

        results_layout.addWidget(right_frame, 3)
        layout.addLayout(results_layout, 1)
        
    def upload_documents(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择文档", "", "Word文档 (*.docx *.doc);;所有文件 (*.*)"
        )
        if files:
            count = self.doc_manager.add_documents(files)
            self.doc_count_label.setText(f"已加载文档: {self.doc_manager.get_document_count()} | 🔒 已加密")
            self.refresh_tag_filter()
            QMessageBox.information(self, "成功", f"成功添加 {count} 个文档\n文档内容已加密存储")

    def manage_documents(self):
        """文档管理对话框"""
        dialog = QDialog(self)
        dialog.setWindowTitle("文档管理")
        dialog.setGeometry(200, 200, 700, 500)

        layout = QVBoxLayout(dialog)

        label = QLabel("📚 已加载的文档（已加密存储）")
        label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        layout.addWidget(label)

        doc_list = QListWidget()
        doc_list.setFont(QFont("Microsoft YaHei", 11))
        doc_list.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)
        for doc in self.doc_manager.documents:
            tags_str = ", ".join(doc.get('tags', [])) if doc.get('tags') else "无标签"
            doc_list.addItem(f"🔒 {doc['filename']} [{tags_str}]")
        layout.addWidget(doc_list)

        btn_layout = QHBoxLayout()

        add_tag_btn = QPushButton("🏷️ 添加标签")
        add_tag_btn.clicked.connect(lambda: self.add_tag_to_doc(doc_list))
        btn_layout.addWidget(add_tag_btn)

        delete_btn = QPushButton("🗑️ 删除选中")
        delete_btn.clicked.connect(lambda: self.batch_delete_docs(doc_list))
        btn_layout.addWidget(delete_btn)

        export_all_btn = QPushButton("📤 批量导出摘要")
        export_all_btn.clicked.connect(lambda: self.batch_export_summaries(doc_list))
        btn_layout.addWidget(export_all_btn)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.close)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        dialog.exec()

    def delete_selected_doc(self, doc_list, dialog):
        """删除选中的文档"""
        current_row = doc_list.currentRow()
        if current_row >= 0:
            doc = self.doc_manager.documents[current_row]
            reply = QMessageBox.question(
                self, "确认删除",
                f"确定要删除文档 '{doc['filename']}' 吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.doc_manager.delete_document(doc['id'])
                doc_list.takeItem(current_row)
                self.doc_count_label.setText(f"已加载文档: {self.doc_manager.get_document_count()} | 🔒 已加密")
                QMessageBox.information(self, "成功", "文档已删除")
        else:
            QMessageBox.warning(self, "提示", "请先选择要删除的文档")

    def add_tag_to_doc(self, doc_list):
        """添加标签"""
        selected = doc_list.selectedItems()
        if not selected:
            QMessageBox.warning(self, "提示", "请先选择文档")
            return

        from PyQt6.QtWidgets import QInputDialog
        tag, ok = QInputDialog.getText(self, "添加标签", "输入标签名称:")

        if ok and tag:
            for item in selected:
                idx = doc_list.row(item)
                self.doc_manager.add_tag(self.doc_manager.documents[idx]['id'], tag)
                tags_str = ", ".join(self.doc_manager.documents[idx].get('tags', []))
                item.setText(f"🔒 {self.doc_manager.documents[idx]['filename']} [{tags_str}]")
            self.refresh_tag_filter()
            QMessageBox.information(self, "成功", f"已添加标签: {tag}")

    def batch_delete_docs(self, doc_list):
        """批量删除"""
        selected = doc_list.selectedItems()
        if not selected:
            QMessageBox.warning(self, "提示", "请先选择要删除的文档")
            return

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除选中的 {len(selected)} 个文档吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            for item in selected:
                idx = doc_list.row(item)
                self.doc_manager.delete_document(self.doc_manager.documents[idx]['id'])
            for item in selected:
                doc_list.takeItem(doc_list.row(item))
            self.doc_count_label.setText(f"已加载文档: {self.doc_manager.get_document_count()} | 🔒 已加密")
            QMessageBox.information(self, "成功", f"已删除 {len(selected)} 个文档")

    def batch_export_summaries(self, doc_list):
        """批量导出摘要"""
        selected = doc_list.selectedItems()
        if not selected:
            QMessageBox.warning(self, "提示", "请先选择文档")
            return

        folder = QFileDialog.getExistingDirectory(self, "选择导出文件夹")
        if folder:
            count = 0
            for item in selected:
                idx = doc_list.row(item)
                doc = self.doc_manager.documents[idx]
                content = self.doc_manager.get_document_content(doc)
                summary = self.search_engine.generate_summary(content)
                filename = f"{folder}/{doc['filename']}_摘要.docx"
                try:
                    self.export_manager.export_summary_to_word(doc['filename'], content, summary, filename)
                    count += 1
                except:
                    pass
            QMessageBox.information(self, "成功", f"已导出 {count} 个摘要到:\n{folder}")

    def show_ai_settings(self):
        """AI设置对话框"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QCheckBox, QLineEdit, QPushButton

        dialog = QDialog(self)
        dialog.setWindowTitle("AI设置")
        dialog.setGeometry(300, 300, 500, 300)

        layout = QVBoxLayout(dialog)

        title = QLabel("🤖 AI增强功能设置")
        title.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        ai_checkbox = QCheckBox("启用AI语义检索和智能摘要")
        ai_checkbox.setChecked(self.use_ai)
        ai_checkbox.setFont(QFont("Microsoft YaHei", 11))
        layout.addWidget(ai_checkbox)

        layout.addWidget(QLabel("DeepSeek API Key:"))
        api_input = QLineEdit()
        api_input.setText(self.api_key)
        api_input.setPlaceholderText("输入你的DeepSeek API密钥")
        layout.addWidget(api_input)

        info = QLabel("💡 提示：启用AI后将使用DeepSeek进行语义检索和摘要生成\n未启用时使用本地TF-IDF算法")
        info.setFont(QFont("Microsoft YaHei", 9))
        info.setStyleSheet("color: #636e72; padding: 10px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        save_btn = QPushButton("💾 保存设置")
        save_btn.clicked.connect(lambda: self.save_ai_settings(ai_checkbox.isChecked(), api_input.text(), dialog))
        layout.addWidget(save_btn)

        dialog.exec()

    def save_ai_settings(self, use_ai, api_key, dialog):
        """保存AI设置"""
        self.use_ai = use_ai
        self.api_key = api_key
        self.search_engine = SearchEngine(use_ai=use_ai, api_key=api_key)
        mode = "AI增强模式" if use_ai else "本地模式"
        QMessageBox.information(self, "成功", f"设置已保存\n当前模式: {mode}")
        dialog.close()

    def on_tag_changed(self, tag):
        """标签过滤"""
        self.current_tags = [] if tag == "全部" else [tag]

    def refresh_tag_filter(self):
        """刷新标签过滤列表"""
        current = self.tag_combo.currentText()
        self.tag_combo.clear()
        self.tag_combo.addItem("全部")

        # 收集所有文档的标签
        all_tags = set()
        for doc in self.doc_manager.documents:
            all_tags.update(doc.get('tags', []))

        # 添加到下拉框
        for tag in sorted(all_tags):
            self.tag_combo.addItem(tag)

        # 恢复之前的选择
        idx = self.tag_combo.findText(current)
        if idx >= 0:
            self.tag_combo.setCurrentIndex(idx)

    def show_history(self):
        """显示历史记录"""
        dialog = QDialog(self)
        dialog.setWindowTitle("搜索历史")
        dialog.setGeometry(300, 300, 600, 400)

        layout = QVBoxLayout(dialog)

        title = QLabel("📜 最近搜索记录")
        title.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        history_list = QListWidget()
        history_list.setFont(QFont("Microsoft YaHei", 11))
        for h in self.history_manager.get_recent():
            history_list.addItem(f"{h['time']} - {h['query']} ({h['result_count']}条结果)")
        history_list.itemDoubleClicked.connect(lambda item: self.use_history(item, dialog))
        layout.addWidget(history_list)

        btn_layout = QHBoxLayout()
        clear_btn = QPushButton("🗑️ 清空历史")
        clear_btn.clicked.connect(lambda: self.clear_history(history_list))
        btn_layout.addWidget(clear_btn)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.close)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

        dialog.exec()

    def use_history(self, item, dialog):
        """使用历史记录"""
        text = item.text()
        query = text.split(" - ")[1].split(" (")[0]
        self.search_input.setText(query)
        dialog.close()
        self.perform_search()

    def clear_history(self, history_list):
        """清空历史"""
        self.history_manager.clear()
        history_list.clear()
        QMessageBox.information(self, "成功", "历史记录已清空")

    def export_results(self):
        """导出检索结果"""
        if not self.search_results:
            QMessageBox.warning(self, "提示", "没有可导出的结果")
            return

        filename, _ = QFileDialog.getSaveFileName(
            self, "导出结果", f"检索结果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx",
            "Word文档 (*.docx)"
        )
        if filename:
            try:
                self.export_manager.export_results_to_word(
                    self.search_results,
                    self.search_input.text(),
                    filename
                )
                QMessageBox.information(self, "成功", f"结果已导出到:\n{filename}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
            
    def perform_search(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, "提示", "请输入检索关键词")
            return

        # 按标签过滤文档
        docs = self.doc_manager.filter_by_tags(self.current_tags) if self.current_tags else self.doc_manager.documents

        self.search_results = self.search_engine.search(query, docs)
        self.results_list.clear()

        if not self.search_results:
            QMessageBox.information(self, "提示", "未找到相关内容")
            return

        # 保存历史
        self.history_manager.add_search(query, len(self.search_results))

        for result in self.search_results:
            item_text = f"📄 {result['filename']} - {result['position']} (相似度: {result['score']:.2%})"
            self.results_list.addItem(item_text)
            
    def show_document_content(self, item):
        index = self.results_list.row(item)

        if index < len(self.search_results):
            result = self.search_results[index]
            self.current_doc = result

            # 高亮关键词
            query = self.search_input.text().strip()
            highlighted_para = self.highlight_keywords(result['paragraph'], query)
            highlighted_content = self.highlight_keywords(result['full_content'][:1500], query)

            html = f"""
            <div style='font-family: Microsoft YaHei; line-height: 1.8;'>
                <h3 style='color: #667eea; margin-bottom: 10px;'>📄 {result['filename']}</h3>
                <p style='color: #636e72; font-size: 13px;'>
                    <b>位置：</b>{result['position']} &nbsp;&nbsp;
                    <b>相似度：</b><span style='color: #00b894;'>{result['score']:.2%}</span>
                </p>
                <hr style='border: 1px solid #dfe6e9; margin: 15px 0;'>
                <h4 style='color: #2c3e50;'>🎯 匹配内容</h4>
                <div style='background: #fff3cd; padding: 15px; border-radius: 8px; border-left: 4px solid #ffc107;'>
                    {highlighted_para}
                </div>
                <hr style='border: 1px solid #dfe6e9; margin: 15px 0;'>
                <h4 style='color: #2c3e50;'>📖 完整文档</h4>
                <div style='color: #636e72;'>
                    {highlighted_content}...
                </div>
            </div>
            """

            self.content_display.setHtml(html)
            self.summary_display.clear()

    def highlight_keywords(self, text, query):
        """高亮关键词"""
        import jieba
        keywords = jieba.lcut(query)
        for kw in keywords:
            if len(kw) > 1:
                text = text.replace(kw, f"<span style='background: #ffeb3b; color: #000; font-weight: bold;'>{kw}</span>")
        return text
            
    def generate_summary(self):
        if not self.current_doc:
            QMessageBox.warning(self, "提示", "请先选择一个文档")
            return

        content = self.current_doc.get('full_content', self.current_doc.get('paragraph', ''))
        summary = self.search_engine.generate_summary(content)
        self.summary_display.setText(summary)

