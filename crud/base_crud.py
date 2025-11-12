from database.connection import DatabaseConnection
from utils.table_info import TableInfo

class BaseCRUD:
    def __init__(self):
        self.db = DatabaseConnection()
        self.table_info = TableInfo()
        self.current_schema = None
        self.current_table = None
        self.current_columns = None
        self.primary_keys = None
    
    def set_current_table(self, schema, table):
        self.current_schema = schema
        self.current_table = table
        self.current_columns = self.table_info.get_table_columns(schema, table)
        self.primary_keys = self.table_info.get_primary_keys(schema, table)
    
    def get_editable_columns(self):
        """Get columns that are not identity columns"""
        if not self.current_columns:
            return []
        return [col for col in self.current_columns if not col[3]]  # col[3] is IS_IDENTITY
    
    def get_display_columns(self):
        """Get columns for display purposes"""
        if not self.current_columns:
            return []
        display_info = []
        for col_name, data_type, is_nullable, is_identity in self.current_columns:
            info = f"{col_name} ({data_type})"
            if is_identity:
                info += " [IDENTITY]"
            if col_name in self.primary_keys:
                info += " [PRIMARY KEY]"
            display_info.append(info)
        return display_info