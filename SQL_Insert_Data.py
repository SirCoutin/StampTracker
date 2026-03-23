import sqlite3
import os

# Connect to the SQLite database (or create it if it doesn't exist)
DB_NAME = '/mnt/c/Users/Admin/Documents/StampProjects/StampTracker/ebay_stamp_tracking.db'

def create_db():
    
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS regions (
                id_region INTEGER PRIMARY KEY AUTOINCREMENT,
                region_name TEXT UNIQUE NOT NULL
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS countries (
                id_country INTEGER PRIMARY KEY AUTOINCREMENT,
                country_name TEXT UNIQUE NOT NULL,
                id_region INTEGER NOT NULL,
                FOREIGN KEY (id_region) REFERENCES regions(id_region)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sold_items (
                URL TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                price TEXT NOT NULL,
                date_sold TEXT NOT NULL,
                stamp_cat_nr TEXT NOT NULL,
                id_country INTEGER,
                id_region INTEGER,
                FOREIGN KEY (id_country) REFERENCES countries(id_country),
                FOREIGN KEY (id_region) REFERENCES regions(id_region)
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
    
    countries_to_insert = [
    (1, 'Brazil', 1),
    (2, 'Oldenburg', 2)
    ]
    
    regions_to_insert = [
    (1, 'South_America'),
    (2, 'German_States')
    ]
    
    try:
        cursor.executemany('''
            INSERT OR IGNORE INTO sold_items (URL, title, price, date_sold, stamp_cat_nr, id_country, id_region) 
            VALUES (:url, :title, :price, :date, :stamp_catalogue_nr, :country, :region  )
        ''', records)
        
    except Exception as e:
        print(f"Database Error: {e}")
        conn.rollback()
        
    cursor.execute("SELECT COUNT(*) FROM countries")
    
    if cursor.fetchone()[0] == 0:
            for country in countries_to_insert:
                cursor.execute("SELECT 1 FROM countries WHERE country_name = ?", (country[1],))
                if cursor.fetchone() is None:
                    cursor.execute("INSERT OR IGNORE INTO countries (id_country, country_name, id_region) VALUES (?, ?, ?)", country)
                    
    conn.commit()
            
    cursor.execute("SELECT COUNT(*) FROM regions")
            
    if cursor.fetchone()[0] == 0:
        for regions in regions_to_insert:
            cursor.execute("INSERT OR IGNORE INTO regions (id_region, region_name) VALUES (?, ?)", regions)
    
    conn.commit()
    
    cursor_rowcount = cursor.rowcount
    print(f"{cursor_rowcount} new records inserted into the database.")
    
    conn.commit()
    conn.close()
    return