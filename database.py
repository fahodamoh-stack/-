import sqlite3

DB_NAME = "database.sqlite"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # جدول التذاكر
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            channel_id TEXT PRIMARY KEY,
            user_id TEXT,
            ticket_type TEXT,
            claimed_by TEXT,
            status TEXT
        )
    """)
    
    # جدول التقييمات
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT,
            user_id TEXT,
            staff_id TEXT,
            ticket_type TEXT,
            rating INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def add_ticket(channel_id, user_id, ticket_type):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO tickets (channel_id, user_id, ticket_type, claimed_by, status) VALUES (?, ?, ?, ?, ?)",
                   (str(channel_id), str(user_id), ticket_type, None, "open"))
    conn.commit()
    conn.close()

def claim_ticket(channel_id, staff_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE tickets SET claimed_by = ? WHERE channel_id = ?", (str(staff_id), str(channel_id)))
    conn.commit()
    conn.close()

def get_ticket(channel_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT user_id, ticket_type, claimed_by, status FROM tickets WHERE channel_id = ?", (str(channel_id),))
    row = cursor.fetchone()
    conn.close()
    return row

def close_ticket_db(channel_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE tickets SET status = 'closed' WHERE channel_id = ?", (str(channel_id),))
    conn.commit()
    conn.close()

def add_rating(ticket_id, user_id, staff_id, ticket_type, rating):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO ratings (ticket_id, user_id, staff_id, ticket_type, rating) VALUES (?, ?, ?, ?, ?)",
                   (str(ticket_id), str(user_id), str(staff_id), ticket_type, rating))
    conn.commit()
    conn.close()

def get_staff_rankings():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT staff_id, AVG(rating) as avg_rating, COUNT(rating) as total_ratings 
        FROM ratings 
        WHERE staff_id IS NOT NULL 
        GROUP BY staff_id 
        ORDER BY avg_rating DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows