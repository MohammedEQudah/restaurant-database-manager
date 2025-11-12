import pyodbc
from config import DATABASE_CONNECTION_STRING
from utils.error_dialog import show_database_error

class DatabaseConnection:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._connection = None
        return cls._instance
    
    def get_connection(self):
        if self._connection is None:
            try:
                self._connection = pyodbc.connect(DATABASE_CONNECTION_STRING)
                # Test the connection with a simple query
                cursor = self._connection.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchall()  # Ensure we read all results
                cursor.close()
            except pyodbc.Error as e:
                # This will be caught by the calling code and shown in the error dialog
                raise e
        return self._connection
    
    def close_connection(self):
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def execute_query(self, query, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            conn.commit()
            return cursor
        except pyodbc.Error as e:
            conn.rollback()
            raise e
    
    def fetch_all(self, query, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            results = cursor.fetchall()
            # Ensure all results are processed
            cursor.nextset()
            return results
        except pyodbc.Error as e:
            raise e
        finally:
            # Always close the cursor
            try:
                cursor.close()
            except:
                pass  # Ignore errors when closing cursor
    
    def fetch_one(self, query, params=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            result = cursor.fetchone()
            # Ensure all results are processed
            cursor.nextset()
            return result
        except pyodbc.Error as e:
            raise e
        finally:
            # Always close the cursor
            try:
                cursor.close()
            except:
                pass  # Ignore errors when closing cursor