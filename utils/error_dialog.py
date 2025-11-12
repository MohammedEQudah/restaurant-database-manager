from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTextEdit, QApplication, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication

class ErrorDialog(QDialog):
    def __init__(self, title, message, detailed_message="", parent=None):
        super().__init__(parent)
        self.title = title
        self.message = message
        self.detailed_message = detailed_message
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(self.title)
        self.setGeometry(300, 300, 600, 400)
        self.setModal(True)
        
        layout = QVBoxLayout()
        
        # Main error message
        main_label = QLabel(self.message)
        main_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #d32f2f; margin: 10px;")
        main_label.setWordWrap(True)
        layout.addWidget(main_label)
        
        # Detailed error message (if provided)
        if self.detailed_message:
            detailed_label = QLabel("Error Details:")
            detailed_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
            layout.addWidget(detailed_label)
            
            self.error_text = QTextEdit()
            self.error_text.setPlainText(self.detailed_message)
            self.error_text.setReadOnly(True)
            self.error_text.setStyleSheet("font-family: monospace; background-color: #f5f5f5; padding: 10px;")
            layout.addWidget(self.error_text)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        if self.detailed_message:
            btn_copy = QPushButton("📋 Copy Error")
            btn_copy.clicked.connect(self.copy_error)
            button_layout.addWidget(btn_copy)
        
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        button_layout.addWidget(btn_close)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def copy_error(self):
        clipboard = QGuiApplication.clipboard()
        error_text = f"{self.title}\n\n{self.message}\n\nError Details:\n{self.detailed_message}"
        clipboard.setText(error_text)
        
        # Show confirmation
        QMessageBox.information(self, "Copied", "Error details copied to clipboard!")

def show_error_dialog(title, message, detailed_message="", parent=None):
    """Convenience function to show error dialog with copy functionality"""
    dialog = ErrorDialog(title, message, detailed_message, parent)
    dialog.exec()

def show_database_error(error, parent=None):
    """Specialized function for database errors"""
    title = "Database Error"
    message = "A database error occurred. You can copy the error details for troubleshooting."
    
    # Extract meaningful information from the error
    if hasattr(error, 'args'):
        detailed_message = "\n".join(str(arg) for arg in error.args)
    else:
        detailed_message = str(error)
    
    show_error_dialog(title, message, detailed_message, parent)