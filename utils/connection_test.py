import pyodbc
from config import DATABASE_CONNECTION_STRING
from utils.error_dialog import show_error_dialog
from PyQt6.QtWidgets import QMessageBox, QDialog, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import QTimer, Qt

class ConnectionTestDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Testing Connection")
        self.setModal(True)
        self.setFixedSize(300, 100)
        
        layout = QVBoxLayout()
        
        self.label = QLabel("Testing database connection...")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate progress
        layout.addWidget(self.progress_bar)
        
        self.setLayout(layout)

def test_database_connection():
    """Test database connection and return status and message"""
    try:
        # Test basic connection
        conn = pyodbc.connect(DATABASE_CONNECTION_STRING, autocommit=True)
        cursor = conn.cursor()
        
        # Test simple query
        cursor.execute("SELECT @@VERSION")
        version = cursor.fetchone()
        
        # Test table access
        cursor.execute("""
            SELECT COUNT(*) 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_TYPE = 'BASE TABLE'
        """)
        table_count = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        return True, f"Connection successful! Found {table_count} tables. SQL Server version: {version[0][:100]}..."
        
    except pyodbc.Error as e:
        error_details = f"ODBC Error: {e}\n\n"
        error_details += f"Error code: {e.args[0] if e.args else 'N/A'}\n"
        
        # Provide specific troubleshooting based on error
        if "HY010" in str(e):
            error_details += "\nTroubleshooting HY010 (Function sequence error):\n"
            error_details += "• This often occurs with cursor handling issues\n"
            error_details += "• Try restarting the application\n"
            error_details += "• Check if multiple applications are accessing the database\n"
        elif "08001" in str(e) or "Cannot open database" in str(e):
            error_details += "\nTroubleshooting connection issues:\n"
            error_details += "• Verify SQL Server is running\n"
            error_details += "• Check the database name in config.py\n"
            error_details += "• Ensure Windows Authentication is enabled\n"
        
        return False, error_details
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"

def show_connection_test_dialog(parent=None):
    """Show a dialog with connection test results"""
    # Create and show progress dialog
    progress_dialog = ConnectionTestDialog(parent)
    
    # Use a timer to ensure the dialog shows and the test runs in the background
    def run_test():
        # Test connection
        success, message = test_database_connection()
        
        # Close progress dialog
        progress_dialog.close()
        
        # Show results
        if success:
            QMessageBox.information(parent, "Connection Test Successful", message)
        else:
            # Use our custom error dialog with copy functionality
            from utils.error_dialog import show_error_dialog
            show_error_dialog(
                "Connection Test Failed",
                "Could not connect to the database.",
                message,
                parent
            )
    
    # Start the test after a short delay to ensure dialog is visible
    QTimer.singleShot(100, run_test)
    
    # Show the dialog modally - this will block until closed
    progress_dialog.exec()