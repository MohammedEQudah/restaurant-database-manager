from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QMessageBox,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QFormLayout, QGroupBox)
from PyQt6.QtCore import Qt
from crud.base_crud import BaseCRUD
from utils.error_dialog import show_error_dialog

class SearchDialog(QDialog):
    def __init__(self, schema, table, parent=None):
        super().__init__(parent)
        self.schema = schema
        self.table = table
        self.crud = BaseCRUD()
        self.crud.set_current_table(schema, table)
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"Search Records - {self.schema}.{self.table}")
        self.setGeometry(200, 200, 900, 600)
        
        layout = QVBoxLayout()
        
        # Search criteria
        criteria_group = QGroupBox("Search Criteria")
        criteria_layout = QFormLayout()
        
        # Column selection
        self.column_combo = QComboBox()
        searchable_columns = []
        for col_name, data_type, is_nullable, is_identity in self.crud.current_columns:
            if not is_identity:
                self.column_combo.addItem(f"{col_name} ({data_type})", col_name)
        
        criteria_layout.addRow(QLabel("Search in:"), self.column_combo)
        
        # Search value
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter search term...")
        criteria_layout.addRow(QLabel("Search for:"), self.search_input)
        
        criteria_group.setLayout(criteria_layout)
        layout.addWidget(criteria_group)
        
        # Search button
        btn_search = QPushButton("Search")
        btn_search.clicked.connect(self.perform_search)
        layout.addWidget(btn_search)
        
        # Results table
        layout.addWidget(QLabel("Search Results:"))
        self.results_table = QTableWidget()
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.results_table)
        
        # Close button
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.reject)
        layout.addWidget(btn_close)
        
        self.setLayout(layout)
    
    def perform_search(self):
        search_column = self.column_combo.currentData()
        search_value = self.search_input.text().strip()
        
        if not search_value:
            QMessageBox.warning(self, "Warning", "Please enter a search term!")
            return
        
        try:
            # Build search query
            query = f"SELECT * FROM [{self.schema}].[{self.table}] WHERE [{search_column}] LIKE ?"
            results = self.crud.db.fetch_all(query, (f'%{search_value}%',))
            
            # Display results
            columns = [col[0] for col in self.crud.current_columns]
            
            self.results_table.setRowCount(len(results))
            self.results_table.setColumnCount(len(columns))
            self.results_table.setHorizontalHeaderLabels(columns)
            
            for row_idx, row in enumerate(results):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if value is not None else "NULL")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.results_table.setItem(row_idx, col_idx, item)
            
            if len(results) == 0:
                QMessageBox.information(self, "Search Results", "No records found matching your criteria.")
            else:
                QMessageBox.information(self, "Search Results", f"Found {len(results)} record(s).")
                
        except Exception as e:
            show_error_dialog(
                "Search Error",
                "Failed to perform search in the database.",
                str(e),
                self
            )