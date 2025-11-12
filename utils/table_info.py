from database.connection import DatabaseConnection

class TableInfo:
    def __init__(self):
        self.db = DatabaseConnection()
    
    def get_all_tables(self):
        query = """
        SELECT TABLE_SCHEMA, TABLE_NAME 
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_TYPE = 'BASE TABLE'
        ORDER BY TABLE_SCHEMA, TABLE_NAME
        """
        try:
            return self.db.fetch_all(query)
        except Exception as e:
            # Re-raise with more context
            raise Exception(f"Failed to fetch tables: {str(e)}")
    
    def get_table_columns(self, schema, table):
        query = """
        SELECT 
            COLUMN_NAME, 
            DATA_TYPE, 
            IS_NULLABLE,
            COLUMNPROPERTY(OBJECT_ID(TABLE_SCHEMA + '.' + TABLE_NAME), COLUMN_NAME, 'IsIdentity') AS IS_IDENTITY
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
        """
        try:
            return self.db.fetch_all(query, (schema, table))
        except Exception as e:
            raise Exception(f"Failed to fetch columns for {schema}.{table}: {str(e)}")
    
    def get_primary_keys(self, schema, table):
        query = """
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ? 
        AND OBJECTPROPERTY(OBJECT_ID(CONSTRAINT_SCHEMA + '.' + CONSTRAINT_NAME), 'IsPrimaryKey') = 1
        ORDER BY ORDINAL_POSITION
        """
        try:
            results = self.db.fetch_all(query, (schema, table))
            return [row[0] for row in results]
        except Exception as e:
            raise Exception(f"Failed to fetch primary keys for {schema}.{table}: {str(e)}")
    
    def get_table_data(self, schema, table):
        query = f"SELECT * FROM [{schema}].[{table}]"
        try:
            return self.db.fetch_all(query)
        except Exception as e:
            raise Exception(f"Failed to fetch data from {schema}.{table}: {str(e)}")