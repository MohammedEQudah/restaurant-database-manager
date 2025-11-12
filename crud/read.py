from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QLabel)
from PyQt6.QtCore import Qt
from crud.base_crud import BaseCRUD

class ReadWidget(QWidget):
    def __init__(self, schema, table, parent=None):
        super().__init__(parent)
        self.schema = schema
        self.table = table
        self.crud = BaseCRUD()
        self.crud.set_current_table(schema, table)
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Title
        title = QLabel(f"Viewing: {self.schema}.{self.table}")
        title.setStyleSheet("font-size: 16px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # Table widget
        self.table_widget = QTableWidget()
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.table_widget)
        
        self.setLayout(layout)
    
    def load_data(self):
        try:
            # Get data
            data = self.crud.table_info.get_table_data(self.schema, self.table)
            columns = [col[0] for col in self.crud.current_columns]
            
            # Setup table
            self.table_widget.setRowCount(len(data))
            self.table_widget.setColumnCount(len(columns))
            self.table_widget.setHorizontalHeaderLabels(columns)
            
            # Populate data
            for row_idx, row in enumerate(data):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if value is not None else "NULL")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.table_widget.setItem(row_idx, col_idx, item)
            
            # Add row count label
            if hasattr(self, 'row_count_label'):
                self.row_count_label.setText(f"Total records: {len(data)}")
            else:
                self.row_count_label = QLabel(f"Total records: {len(data)}")
                self.layout().addWidget(self.row_count_label)
                
        except Exception as e:
            self.table_widget.setRowCount(0)
            self.table_widget.setColumnCount(1)
            self.table_widget.setHorizontalHeaderLabels(["Error"])
            self.table_widget.setItem(0, 0, QTableWidgetItem(f"Failed to load data: {str(e)}"))