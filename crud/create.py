from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QComboBox, QMessageBox,
                             QFormLayout, QGroupBox)
from crud.base_crud import BaseCRUD
from utils.error_dialog import show_error_dialog

class CreateDialog(QDialog):
    def __init__(self, schema, table, parent=None):
        super().__init__(parent)
        self.schema = schema
        self.table = table
        self.crud = BaseCRUD()
        self.crud.set_current_table(schema, table)
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"Add New Record - {self.schema}.{self.table}")
        self.setGeometry(300, 300, 500, 400)
        
        layout = QVBoxLayout()
        
        # Form group
        form_group = QGroupBox("Record Details")
        form_layout = QFormLayout()
        
        self.input_widgets = {}
        editable_columns = self.crud.get_editable_columns()
        
        for col_name, data_type, is_nullable, is_identity in editable_columns:
            label = f"{col_name} ({data_type})"
            if is_nullable == 'NO':
                label += " *"
            
            input_widget = QLineEdit()
            input_widget.setPlaceholderText(f"Enter {data_type} value")
            form_layout.addRow(QLabel(label), input_widget)
            self.input_widgets[col_name] = input_widget
        
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        btn_save = QPushButton("Save Record")
        btn_cancel = QPushButton("Cancel")
        
        btn_save.clicked.connect(self.save_record)
        btn_cancel.clicked.connect(self.reject)
        
        button_layout.addWidget(btn_save)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def save_record(self):
        try:
            values = {}
            for col_name, (col_name_full, data_type, is_nullable, is_identity) in zip(
                self.input_widgets.keys(), self.crud.get_editable_columns()):
                
                widget = self.input_widgets[col_name]
                value = widget.text().strip()
                
                if value == "" and is_nullable == 'NO':
                    QMessageBox.warning(self, "Validation Error", 
                                      f"{col_name} is required!")
                    widget.setFocus()
                    return
                
                # Convert data types
                if value:
                    if 'int' in data_type.lower():
                        try:
                            values[col_name] = int(value)
                        except ValueError:
                            QMessageBox.warning(self, "Validation Error",
                                              f"{col_name} must be an integer!")
                            return
                    elif any(num_type in data_type.lower() for num_type in ['decimal', 'numeric', 'float', 'real']):
                        try:
                            values[col_name] = float(value)
                        except ValueError:
                            QMessageBox.warning(self, "Validation Error",
                                              f"{col_name} must be a number!")
                            return
                    else:
                        values[col_name] = value
                else:
                    values[col_name] = None
            
            # Build and execute INSERT query
            columns = ", ".join([f"[{col}]" for col in values.keys()])
            placeholders = ", ".join(["?"] * len(values))
            query = f"INSERT INTO [{self.schema}].[{self.table}] ({columns}) VALUES ({placeholders})"
            
            self.crud.db.execute_query(query, list(values.values()))
            
            QMessageBox.information(self, "Success", "Record added successfully!")
            self.accept()
            
        except Exception as e:
            show_error_dialog(
                "Error Adding Record",
                "Failed to add new record to the database.",
                str(e),
                self
            )