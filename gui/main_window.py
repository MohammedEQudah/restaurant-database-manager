from PyQt6.QtWidgets import (QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
                             QPushButton, QLabel, QStackedWidget, QMessageBox,
                             QToolBar, QStatusBar)
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt, QTimer

from gui.table_selector import TableSelectorDialog
from crud.read import ReadWidget
from crud.create import CreateDialog
from crud.update import UpdateDialog
from crud.delete import DeleteDialog
from crud.search import SearchDialog
from database.connection import DatabaseConnection
from utils.error_dialog import show_database_error
from utils.connection_test import show_connection_test_dialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_schema = None
        self.current_table = None
        self.db = DatabaseConnection()
        self.init_ui()
        # Test connection first, then show table selector
        self.initialize_application()
    
    def initialize_application(self):
        """Initialize the application with connection test"""
        # Test connection before showing table selector
        from utils.connection_test import test_database_connection
        success, message = test_database_connection()
        
        if success:
            self.statusBar().showMessage("Connection successful - Loading tables...")
            # Automatically show table selector after successful connection
            QTimer.singleShot(100, self.select_table)
        else:
            # Show error but still allow user to try manually
            self.statusBar().showMessage("Connection failed - Use 'Test Connection' to troubleshoot")
            show_database_error(Exception(message), self)
    
    def init_ui(self):
        self.setWindowTitle("Restaurant Database Manager")
        self.setGeometry(100, 100, 1200, 800)
        
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Create toolbar
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        # Table selection action
        select_table_action = QAction("Select Table", self)
        select_table_action.triggered.connect(self.select_table)
        toolbar.addAction(select_table_action)
        
        # Test connection action
        test_connection_action = QAction("Test Connection", self)
        test_connection_action.triggered.connect(self.test_connection)
        toolbar.addAction(test_connection_action)
        
        # Refresh action
        refresh_action = QAction("Refresh", self)
        refresh_action.triggered.connect(self.refresh_data)
        toolbar.addAction(refresh_action)
        
        # Current table display
        self.table_label = QLabel("No table selected")
        self.table_label.setStyleSheet("font-size: 14px; font-weight: bold; padding: 10px; background-color: #f0f0f0; border: 1px solid #ccc; border-radius: 5px;")
        self.table_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.table_label)
        
        # CRUD buttons
        button_layout = QHBoxLayout()
        
        self.btn_view = QPushButton("📋 View Records")
        self.btn_add = QPushButton("➕ Add Record")
        self.btn_edit = QPushButton("✏️ Edit Records")
        self.btn_delete = QPushButton("🗑️ Delete Records")
        self.btn_search = QPushButton("🔍 Search Records")
        
        # Set button styles - FIXED: Added proper text colors
        button_style = """
            QPushButton {
                font-size: 12px;
                font-weight: bold;
                padding: 8px 12px;
                border: 1px solid #ccc;
                border-radius: 5px;
                background-color: #f8f9fa;
                color: #212529;  /* Added: Dark text color */
            }
            QPushButton:hover {
                background-color: #e9ecef;
                color: #212529;  /* Added: Dark text color on hover */
            }
            QPushButton:pressed {
                background-color: #dee2e6;
                color: #212529;  /* Added: Dark text color when pressed */
            }
            QPushButton:disabled {
                background-color: #e9ecef;
                color: #6c757d;  /* Added: Gray text when disabled */
            }
        """
        
        for btn in [self.btn_view, self.btn_add, self.btn_edit, self.btn_delete, self.btn_search]:
            btn.setStyleSheet(button_style)
            btn.setEnabled(False)
            button_layout.addWidget(btn)
        
        self.btn_view.clicked.connect(self.view_records)
        self.btn_add.clicked.connect(self.add_record)
        self.btn_edit.clicked.connect(self.edit_records)
        self.btn_delete.clicked.connect(self.delete_records)
        self.btn_search.clicked.connect(self.search_records)
        
        layout.addLayout(button_layout)
        
        # Stacked widget for content
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)
        
        # Initial message widget
        self.initial_message = QLabel("Please select a table to get started")
        self.initial_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.initial_message.setStyleSheet("font-size: 16px; color: #6c757d; padding: 50px;")
        self.stacked_widget.addWidget(self.initial_message)
        
        # Status bar
        self.statusBar().showMessage("Ready - Please select a table")
    
    def test_connection(self):
        """Test database connection"""
        show_connection_test_dialog(self)
    
    def select_table(self):
        try:
            dialog = TableSelectorDialog(self)
            if dialog.exec():
                schema, table = dialog.get_selected_table()
                self.current_schema = schema
                self.current_table = table
                self.table_label.setText(f"Current Table: {schema}.{table}")
                
                # Enable CRUD buttons
                for btn in [self.btn_view, self.btn_add, self.btn_edit, self.btn_delete, self.btn_search]:
                    btn.setEnabled(True)
                
                # Show view by default
                self.view_records()
                
                self.statusBar().showMessage(f"Table selected: {schema}.{table}")
            else:
                # If user cancels and no table is selected
                if not self.current_schema or not self.current_table:
                    self.table_label.setText("No table selected - Please select a table to continue")
                    for btn in [self.btn_view, self.btn_add, self.btn_edit, self.btn_delete, self.btn_search]:
                        btn.setEnabled(False)
                    self.stacked_widget.setCurrentWidget(self.initial_message)
                    self.statusBar().showMessage("No table selected - Please use 'Select Table' from toolbar")
        except Exception as e:
            show_database_error(e, self)
    
    def refresh_data(self):
        """Refresh the current view"""
        if self.current_schema and self.current_table:
            self.view_records()
            self.statusBar().showMessage("Data refreshed")
        else:
            self.statusBar().showMessage("No table selected - cannot refresh")
    
    def view_records(self):
        if not self.current_schema or not self.current_table:
            QMessageBox.warning(self, "Warning", "Please select a table first!")
            return
        
        # Clear stacked widget
        for i in reversed(range(self.stacked_widget.count())):
            widget = self.stacked_widget.widget(i)
            if widget != self.initial_message:
                self.stacked_widget.removeWidget(widget)
        
        read_widget = ReadWidget(self.current_schema, self.current_table)
        self.stacked_widget.addWidget(read_widget)
        self.stacked_widget.setCurrentWidget(read_widget)
    
    def add_record(self):
        if not self.current_schema or not self.current_table:
            QMessageBox.warning(self, "Warning", "Please select a table first!")
            return
        
        dialog = CreateDialog(self.current_schema, self.current_table, self)
        if dialog.exec():
            self.view_records()  # Refresh view
            self.statusBar().showMessage("Record added successfully")
    
    def edit_records(self):
        if not self.current_schema or not self.current_table:
            QMessageBox.warning(self, "Warning", "Please select a table first!")
            return
        
        dialog = UpdateDialog(self.current_schema, self.current_table, self)
        if dialog.exec():
            self.view_records()  # Refresh view
            self.statusBar().showMessage("Record updated successfully")
    
    def delete_records(self):
        if not self.current_schema or not self.current_table:
            QMessageBox.warning(self, "Warning", "Please select a table first!")
            return
        
        dialog = DeleteDialog(self.current_schema, self.current_table, self)
        if dialog.exec():
            self.view_records()  # Refresh view
            self.statusBar().showMessage("Record deleted successfully")
    
    def search_records(self):
        if not self.current_schema or not self.current_table:
            QMessageBox.warning(self, "Warning", "Please select a table first!")
            return
        
        dialog = SearchDialog(self.current_schema, self.current_table, self)
        dialog.exec()