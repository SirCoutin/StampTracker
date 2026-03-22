import sqlite3
import os

# Connect to the SQLite database (or create it if it doesn't exist)
DB_NAME = '/mnt/c/Users/Admin/Documents/StampProjects/StampTracker/ebay_stamp_tracking.db'

def create_db():
    
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sold_items (
                URL text primary key,
                title TEXT NOT NULL,
                price TEXT NOT NULL,
                date_sold TEXT NOT NULL
            )
        ''')

        conn.commit()
        print("Database created successfully.")
        conn.close()
        return
    else:
        print("Database already exists. Skipping creation.")
        return
    
def insert_data(records):
    conn = sqlite3.connect(DB_NAME)
    
    cursor = conn.cursor()
    
    try:
        cursor.executemany('''
            INSERT OR IGNORE INTO sold_items (URL, title, price, date_sold) 
            VALUES (:url, :title, :price, :date)
        ''', records)
        
    except Exception as e:
        print(f"Database Error: {e}")
        conn.rollback()
    
    cursor_rowcount = cursor.rowcount
    print(f"{cursor_rowcount} new records inserted into the database.")
    
    conn.commit()
    conn.close()
    return