import sqlite3
import os

class DBManager:
    def __init__(self, db_path="neurodesk.db"):
        self.db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), db_path)
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Notes Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Chat History Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT,
                message TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

    # --- Notes Methods ---
    def add_note(self, title, content):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO notes (title, content) VALUES (?, ?)', (title, content))
        conn.commit()
        note_id = cursor.lastrowid
        conn.close()
        return note_id

    def get_all_notes(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, title, content, created_at FROM notes ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        return [{'id': r[0], 'title': r[1], 'content': r[2], 'created_at': r[3]} for r in rows]

    def update_note(self, note_id, title, content):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE notes SET title = ?, content = ? WHERE id = ?', (title, content, note_id))
        conn.commit()
        conn.close()

    def delete_note(self, note_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM notes WHERE id = ?', (note_id,))
        conn.commit()
        conn.close()

    # --- Chat Methods ---
    def add_chat_message(self, sender, message):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO chat_history (sender, message) VALUES (?, ?)', (sender, message))
        conn.commit()
        conn.close()

    def get_chat_history(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT sender, message FROM chat_history ORDER BY timestamp ASC')
        rows = cursor.fetchall()
        conn.close()
        return [{'sender': r[0], 'message': r[1]} for r in rows]

    # --- Dashboard Methods ---
    def get_dashboard_stats(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM notes")
        notes_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM chat_history WHERE sender='User'")
        chat_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_notes": notes_count,
            "user_prompts": chat_count
        }

# Global database instance
db = DBManager()
