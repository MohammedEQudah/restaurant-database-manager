from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QMessageBox, QTableWidget, 
                             QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import Qt
from crud.base_crud import BaseCRUD
from utils.error_dialog import show_error_dialog

class DeleteDialog(QDialog):
    def __init__(self, schema, table, parent=None):
        super().__init__(parent)
        self.schema = schema
        self.table = table
        self.crud = BaseCRUD()
        self.crud.set_current_table(schema, table)
        self.init_ui()
        self.load_records()
    
    def init_ui(self):
        self.setWindowTitle(f"Delete Records - {self.schema}.{self.table}")
        self.setGeometry(200, 200, 800, 600)
        
        layout = QVBoxLayout()
        
        # Instructions
        layout.addWidget(QLabel("Select record to delete:"))
        
        # Records table
        self.records_table = QTableWidget()
        self.records_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        layout.addWidget(self.records_table)
        
        # Buttons
        button_layout = QHBoxLayout()
        btn_delete = QPushButton("Delete Selected Record")
        btn_cancel = QPushButton("Close")
        
        btn_delete.clicked.connect(self.delete_record)
        btn_cancel.clicked.connect(self.reject)
        
        button_layout.addWidget(btn_delete)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_records(self):
        try:
            data = self.crud.table_info.get_table_data(self.schema, self.table)
            columns = [col[0] for col in self.crud.current_columns]
            
            self.records_table.setRowCount(len(data))
            self.records_table.setColumnCount(len(columns))
            self.records_table.setHorizontalHeaderLabels(columns)
            
            for row_idx, row in enumerate(data):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if value is not None else "NULL")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.records_table.setItem(row_idx, col_idx, item)
                    
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load records: {str(e)}")
    
    def delete_record(self):
        selected_items = self.records_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Warning", "Please select a record to delete!")
            return
        
        row = selected_items[0].row()
        
        # Get primary key values for confirmation
        pk_values = []
        for pk in self.crud.primary_keys:
            for col_idx, (col_name, _, _, _) in enumerate(self.crud.current_columns):
                if col_name == pk:
                    pk_values.append((pk, self.records_table.item(row, col_idx).text()))
                    break
        
        pk_display = ", ".join([f"{pk}={val}" for pk, val in pk_values])
        
        reply = QMessageBox.question(
            self, 
            "Confirm Delete", 
            f"Are you sure you want to delete record with:\n{pk_display}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Build WHERE clause
                where_parts = []
                where_values = []
                for pk, value in pk_values:
                    where_parts.append(f"[{pk}] = ?")
                    where_values.append(value)
                
                where_clause = " AND ".join(where_parts)
                query = f"DELETE FROM [{self.schema}].[{self.table}] WHERE {where_clause}"
                
                self.crud.db.execute_query(query, where_values)
                
                QMessageBox.information(self, "Success", "Record deleted successfully!")
                self.load_records()  # Refresh table
                
            except Exception as e:
                show_error_dialog(
                    "Error Deleting Record",
                    "Failed to delete the record from the database.",
                    str(e),
                    self
                )