from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QListWidget, QPushButton, QMessageBox,
                             QProgressBar)
from PyQt6.QtCore import Qt, QTimer
from utils.table_info import TableInfo
from utils.error_dialog import show_database_error  # Updated import

class TableSelectorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.table_info = TableInfo()
        self.selected_table = None
        self.init_ui()
        # Load tables after a short delay to show progress
        QTimer.singleShot(100, self.load_tables)
    
    def init_ui(self):
        self.setWindowTitle("Select Database Table")
        self.setGeometry(300, 300, 500, 600)
        
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Select a Table from Your Database")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Instructions
        instructions = QLabel("Double-click a table or select and click 'Select Table'")
        instructions.setStyleSheet("color: #6c757d; margin: 5px;")
        instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(instructions)
        
        # Progress bar (initially hidden)
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Table list
        self.table_list = QListWidget()
        self.table_list.itemDoubleClicked.connect(self.on_table_selected)
        layout.addWidget(self.table_list)
        
        # Status label
        self.status_label = QLabel("Loading tables...")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        btn_select = QPushButton("Select Table")
        btn_refresh = QPushButton("Refresh List")
        btn_cancel = QPushButton("Cancel")
        
        btn_select.clicked.connect(self.on_table_selected)
        btn_refresh.clicked.connect(self.load_tables)
        btn_cancel.clicked.connect(self.reject)
        
        button_layout.addWidget(btn_select)
        button_layout.addWidget(btn_refresh)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_tables(self):
        self.progress_bar.setVisible(True)
        self.status_label.setText("Loading tables from database...")
        self.table_list.clear()
        
        try:
            tables = self.table_info.get_all_tables()
            
            if not tables:
                self.status_label.setText("No tables found in the database")
                self.table_list.addItem("No tables available")
            else:
                for schema, table in tables:
                    self.table_list.addItem(f"{schema}.{table}")
                self.status_label.setText(f"Found {len(tables)} table(s). Select one to continue.")
                
        except Exception as e:
            error_msg = f"Database Error: {str(e)}"
            self.status_label.setText(error_msg)
            self.table_list.addItem("Error connecting to database")
            self.table_list.addItem("Please check your connection settings")
            
            # Use the new error dialog with copy functionality
            show_database_error(e, self)
            
        finally:
            self.progress_bar.setVisible(False)
    
    def on_table_selected(self):
        current_item = self.table_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a table from the list!")
            return
        
        table_full_name = current_item.text()
        
        # Don't proceed if it's an error message
        if "No tables" in table_full_name or "Error" in table_full_name:
            QMessageBox.warning(self, "Warning", "Please select a valid table from the list!")
            return
        
        try:
            schema, table = table_full_name.split('.')
            self.selected_table = (schema, table)
            self.accept()
        except ValueError:
            QMessageBox.warning(self, "Error", "Invalid table format selected!")
    
    def get_selected_table(self):
        return self.selected_table