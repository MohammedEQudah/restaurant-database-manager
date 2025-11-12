from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QMessageBox,
                             QFormLayout, QGroupBox, QTableWidget, QTableWidgetItem,
                             QHeaderView)
from PyQt6.QtCore import Qt
from crud.base_crud import BaseCRUD
from utils.error_dialog import show_error_dialog

class UpdateDialog(QDialog):
    def __init__(self, schema, table, parent=None):
        super().__init__(parent)
        self.schema = schema
        self.table = table
        self.crud = BaseCRUD()
        self.crud.set_current_table(schema, table)
        self.selected_record = None
        self.init_ui()
        self.load_records()
    
    def init_ui(self):
        self.setWindowTitle(f"Update Records - {self.schema}.{self.table}")
        self.setGeometry(200, 200, 800, 600)
        
        layout = QVBoxLayout()
        
        # Records table
        layout.addWidget(QLabel("Select record to update:"))
        self.records_table = QTableWidget()
        self.records_table.itemSelectionChanged.connect(self.on_record_selected)
        layout.addWidget(self.records_table)
        
        # Update form
        self.form_group = QGroupBox("Update Record")
        self.form_layout = QFormLayout()
        self.form_group.setLayout(self.form_layout)
        self.form_group.setEnabled(False)
        layout.addWidget(self.form_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        btn_update = QPushButton("Update Record")
        btn_cancel = QPushButton("Close")
        
        btn_update.clicked.connect(self.update_record)
        btn_cancel.clicked.connect(self.reject)
        
        button_layout.addWidget(btn_update)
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
            self.records_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
            
            for row_idx, row in enumerate(data):
                for col_idx, value in enumerate(row):
                    item = QTableWidgetItem(str(value) if value is not None else "NULL")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                    self.records_table.setItem(row_idx, col_idx, item)
                    
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load records: {str(e)}")
    
    def on_record_selected(self):
        selected_items = self.records_table.selectedItems()
        if not selected_items:
            return
        
        row = selected_items[0].row()
        self.selected_record = []
        
        # Get all values for the selected row
        for col in range(self.records_table.columnCount()):
            self.selected_record.append(self.records_table.item(row, col).text())
        
        self.create_update_form()
    
    def create_update_form(self):
        # Clear existing form
        for i in reversed(range(self.form_layout.count())): 
            self.form_layout.itemAt(i).widget().setParent(None)
        
        self.input_widgets = {}
        editable_columns = []
        
        # Get editable columns (non-primary key, non-identity)
        for idx, (col_name, data_type, is_nullable, is_identity) in enumerate(self.crud.current_columns):
            if col_name not in self.crud.primary_keys and not is_identity:
                editable_columns.append((idx, col_name, data_type, is_nullable))
        
        for idx, col_name, data_type, is_nullable in editable_columns:
            label = f"{col_name} ({data_type})"
            current_value = self.selected_record[idx]
            
            input_widget = QLineEdit(current_value)
            input_widget.setPlaceholderText(f"Enter {data_type} value")
            self.form_layout.addRow(QLabel(label), input_widget)
            self.input_widgets[col_name] = input_widget
        
        self.form_group.setEnabled(len(editable_columns) > 0)
        if not editable_columns:
            self.form_layout.addRow(QLabel("No editable columns available"))
    
    def update_record(self):
        if not self.selected_record:
            QMessageBox.warning(self, "Warning", "Please select a record first!")
            return
        
        try:
            updates = {}
            for col_name, widget in self.input_widgets.items():
                new_value = widget.text().strip()
                if new_value:
                    # Find column info for type conversion
                    for idx, (col_name_full, data_type, is_nullable, is_identity) in enumerate(self.crud.current_columns):
                        if col_name_full == col_name:
                            if 'int' in data_type.lower():
                                updates[col_name] = int(new_value)
                            elif any(num_type in data_type.lower() for num_type in ['decimal', 'numeric', 'float', 'real']):
                                updates[col_name] = float(new_value)
                            else:
                                updates[col_name] = new_value
                            break
            
            if not updates:
                QMessageBox.warning(self, "Warning", "No changes made!")
                return
            
            # Build SET clause
            set_clause = ", ".join([f"[{col}] = ?" for col in updates.keys()])
            
            # Build WHERE clause using primary keys
            where_parts = []
            where_values = []
            for pk in self.crud.primary_keys:
                for idx, (col_name, _, _, _) in enumerate(self.crud.current_columns):
                    if col_name == pk:
                        where_parts.append(f"[{pk}] = ?")
                        where_values.append(self.selected_record[idx])
                        break
            
            where_clause = " AND ".join(where_parts)
            query = f"UPDATE [{self.schema}].[{self.table}] SET {set_clause} WHERE {where_clause}"
            
            self.crud.db.execute_query(query, list(updates.values()) + where_values)
            
            QMessageBox.information(self, "Success", "Record updated successfully!")
            self.load_records()  # Refresh table
            
        except Exception as e:
            show_error_dialog(
                "Error Updating Record",
                "Failed to update the record in the database.",
                str(e),
                self
            )