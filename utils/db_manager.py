# utils/db_manager.py

import sqlite3

def setup_database(db_name="extracted_data.db"):
    """Connects to the database and creates the main tables if they don't exist."""
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pdf_tables (
            table_id INTEGER PRIMARY KEY AUTOINCREMENT,
            page_num INTEGER,
            table_index INTEGER,
            rows_count INTEGER,
            cols_count INTEGER,
            file_path TEXT
        );
    ''')
    conn.commit()
    return conn

def close_database_connection(conn):
    """Closes the database connection."""
    if conn:
        conn.close()
        print("Database connection closed.")