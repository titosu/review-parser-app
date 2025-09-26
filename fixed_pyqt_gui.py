#!/usr/bin/env python3
"""
PyQt5 GUI界面 - 电商评论数据解析工具 (修复版)
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QLineEdit, QTextEdit, QFileDialog, 
    QMessageBox, QProgressBar, QGroupBox, QStatusBar, QSizePolicy
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, pyqtSlot
from PyQt5.QtGui import QFont, QIcon
from parse_reviews import parse_reviews

class ProcessingThread(QThread):
    """处理线程类，用于在后台执行数据处理任务"""
    progress_update = pyqtSignal(str)
    finished_signal = pyqtSignal(str, str, str)  # result_file, image_folder, error_message
    progress_signal = pyqtSignal(int)

    def __init__(self, file_path, output_dir=None):
        super().__init__()
        self.file_path = file_path
        self.output_dir = output_dir

    def run(self):
        try:
            self.progress_signal.emit(10)
            self.progress_update.emit("正在解析评论数据...")
            
            # 执行实际的数据处理
            result_file = parse_reviews(self.file_path, output_dir=self.output_dir)
            
            self.progress_signal.emit(80)
            self.progress_update.emit("处理完成，正在准备结果...")
            
            # 确定实际的输出路径
            if self.output_dir:
                actual_result_file = os.path.join(self.output_dir, os.path.basename(result_file))
                actual_image_folder = os.path.join(self.output_dir, os.path.splitext(os.path.basename(result_file))[0])
            else:
                actual_result_file = result_file
                actual_image_folder = os.path.splitext(result_file)[0]
            
            self.progress_signal.emit(100)
            self.finished_signal.emit(actual_result_file, actual_image_folder, "")
        except Exception as e:
            self.finished_signal.emit("", "", str(e))

class ReviewParserGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.file_path = ""
        self.output_dir = ""
        self.processing_thread = None
        self.init_ui()
        
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("电商评论数据解析工具 - PyQt5版")
        self.setGeometry(100, 100, 900, 700)
        self.setMinimumSize(800, 600)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 标题
        title_label = QLabel("AliExpress评论数据处理工具")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            font-size: 24px; 
            font-weight: bold; 
            color: #2c3e50; 
            margin: 20px;
        """)
        main_layout.addWidget(title_label)
        
        # 说明区域
        instruction_group = QGroupBox("使用说明")
        instruction_layout = QVBoxLayout()
        instruction_text = QLabel("""
1. 点击"选择文件"按钮选择要处理的TXT文件
2. （可选）点击"选择目录"按钮指定输出目录
3. 点击"开始处理"按钮执行数据处理
4. 实时查看处理进度和结果
        """)
        instruction_text.setStyleSheet("font-size: 14px;")
        instruction_layout.addWidget(instruction_text)
        instruction_group.setLayout(instruction_layout)
        main_layout.addWidget(instruction_group)
        
        # 文件选择区域
        file_group = QGroupBox("文件选择")
        file_layout = QVBoxLayout()
        
        # 文件路径选择
        file_path_layout = QHBoxLayout()
        file_path_layout.addWidget(QLabel("文件路径:"))
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setReadOnly(True)
        file_path_layout.addWidget(self.file_path_edit)
        self.browse_file_btn = QPushButton("选择文件")
        self.browse_file_btn.clicked.connect(self.browse_file)
        file_path_layout.addWidget(self.browse_file_btn)
        file_layout.addLayout(file_path_layout)
        
        # 输出目录选择
        dir_path_layout = QHBoxLayout()
        dir_path_layout.addWidget(QLabel("输出目录:"))
        self.dir_path_edit = QLineEdit()
        self.dir_path_edit.setReadOnly(True)
        dir_path_layout.addWidget(self.dir_path_edit)
        self.browse_dir_btn = QPushButton("选择目录")
        self.browse_dir_btn.clicked.connect(self.browse_directory)
        dir_path_layout.addWidget(self.browse_dir_btn)
        file_layout.addLayout(dir_path_layout)
        
        file_group.setLayout(file_layout)
        main_layout.addWidget(file_group)
        
        # 控制按钮区域
        control_layout = QHBoxLayout()
        control_layout.addStretch()
        
        self.process_btn = QPushButton("开始处理")
        self.process_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.process_btn.clicked.connect(self.start_processing)
        control_layout.addWidget(self.process_btn)
        
        self.exit_btn = QPushButton("退出")
        self.exit_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        self.exit_btn.clicked.connect(self.close_application)
        control_layout.addWidget(self.exit_btn)
        
        control_layout.addStretch()
        main_layout.addLayout(control_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        main_layout.addWidget(self.progress_bar)
        
        self.progress_label = QLabel("就绪")
        self.progress_label.setAlignment(Qt.AlignCenter)
        self.progress_label.setStyleSheet("font-size: 14px; color: #7f8c8d;")
        main_layout.addWidget(self.progress_label)
        
        # 结果显示区域
        result_group = QGroupBox("处理结果")
        result_layout = QVBoxLayout()
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setStyleSheet("""
            font-family: Consolas, Monaco, monospace;
            font-size: 13px;
        """)
        result_layout.addWidget(self.result_text)
        result_group.setLayout(result_layout)
        main_layout.addWidget(result_group)
        
        # 状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪 - 程序已启动")
        
        # 初始化结果显示
        self.result_text.append("欢迎使用评论数据处理工具！\n")
        self.result_text.append("请按照以下步骤操作：")
        self.result_text.append("1. 点击'选择文件'按钮选择要处理的TXT文件")
        self.result_text.append("2. （可选）点击'选择目录'按钮指定输出目录")
        self.result_text.append("3. 点击'开始处理'按钮执行数据处理")
        self.result_text.append("4. 实时查看处理进度和结果\n")
        
    def browse_file(self):
        """选择文件"""
        # 使用选项来确保对话框正常工作
        options = QFileDialog.Options()
        # 注释掉这行以使用系统原生对话框
        # options |= QFileDialog.DontUseNativeDialog
        file_path, _ = QFileDialog.getOpenFileName(
            self, 
            "选择TXT文件", 
            "", 
            "Text Files (*.txt);;All Files (*)",
            options=options
        )
        
        if file_path:
            self.file_path = file_path
            self.file_path_edit.setText(file_path)
            self.status_bar.showMessage(f"已选择文件: {os.path.basename(file_path)}")
            self.result_text.append(f"[信息] 已选择文件: {os.path.basename(file_path)}")
            
    def browse_directory(self):
        """选择目录"""
        # 使用选项来确保对话框正常工作
        options = QFileDialog.Options()
        # 注释掉这行以使用系统原生对话框
        # options |= QFileDialog.DontUseNativeDialog
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录", options=options)
        
        if dir_path:
            self.output_dir = dir_path
            self.dir_path_edit.setText(dir_path)
            self.status_bar.showMessage(f"已选择目录: {os.path.basename(dir_path)}")
            self.result_text.append(f"[信息] 已选择输出目录: {os.path.basename(dir_path)}")
            
    def start_processing(self):
        """开始处理"""
        if not self.file_path:
            QMessageBox.warning(self, "警告", "请先选择一个TXT文件")
            return
            
        if not os.path.exists(self.file_path):
            QMessageBox.critical(self, "错误", "选择的文件不存在")
            return
            
        # 禁用处理按钮防止重复点击
        self.process_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.progress_label.setText("处理进度: 0%")
        self.result_text.clear()
        self.result_text.append(f"开始处理文件: {self.file_path}")
        self.result_text.append("="*70)
        self.result_text.append("[步骤] 正在解析评论数据...")
        
        # 创建并启动处理线程
        self.processing_thread = ProcessingThread(self.file_path, self.output_dir if self.output_dir else None)
        self.processing_thread.progress_update.connect(self.update_progress_text)
        self.processing_thread.progress_signal.connect(self.update_progress_bar)
        self.processing_thread.finished_signal.connect(self.processing_finished)
        self.processing_thread.start()
        
    def update_progress_text(self, message):
        """更新进度文本"""
        self.result_text.append(f"[步骤] {message}")
        
    def update_progress_bar(self, value):
        """更新进度条"""
        self.progress_bar.setValue(value)
        self.progress_label.setText(f"处理进度: {value}%")
        
    def processing_finished(self, result_file, image_folder, error_message):
        """处理完成回调"""
        if error_message:
            # 处理出错
            self.result_text.append(f"\n处理过程中发生错误:\n{error_message}")
            self.status_bar.showMessage("处理失败")
            QMessageBox.critical(self, "错误", f"处理过程中发生错误:\n{error_message}")
        else:
            # 处理成功
            result_msg = f"""
处理完成！

输入文件: {self.file_path}
输出目录: {self.output_dir if self.output_dir else '与输入文件相同目录'}

处理结果:
- CSV文件: {result_file}
- 图片文件夹: {image_folder}

处理已完成，请查看结果文件。
            """
            self.result_text.append(result_msg)
            self.status_bar.showMessage("处理完成")
            QMessageBox.information(self, "完成", "数据处理已完成！")
            
        # 重新启用处理按钮
        self.process_btn.setEnabled(True)
        self.progress_label.setText("处理完成")
        
    @pyqtSlot()
    def close_application(self):
        """关闭应用程序"""
        self.close()

def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用程序属性
    app.setApplicationName("电商评论数据解析工具")
    app.setApplicationVersion("1.0")
    
    # 创建并显示主窗口
    window = ReviewParserGUI()
    window.show()
    
    # 运行应用程序
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()