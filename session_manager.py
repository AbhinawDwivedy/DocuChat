import sqlite3
import json
import os
import uuid
from datetime import datetime

class SessionManager:
    def __init__(self, db_path="data/sessions.db"):
        self.db_path = db_path
        self._ensure_db()

    def _ensure_db(self):
        """Ensures the database and tables exist."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Sessions table
        c.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            title TEXT,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
        ''')
        
        # Messages table
        c.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            role TEXT,
            content TEXT,
            sources TEXT,
            timestamp TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES sessions (id)
        )
        ''')
        
        conn.commit()
        conn.close()

    def create_session(self, title="New Conversation"):
        """Creates a new session and returns its ID."""
        session_id = str(uuid.uuid4())
        now = datetime.now()
        
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            'INSERT INTO sessions (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)',
            (session_id, title, now, now)
        )
        conn.commit()
        conn.close()
        return session_id

    def add_message(self, session_id, role, content, sources=None):
        """Adds a message to a session."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        sources_json = json.dumps(sources) if sources else None
        now = datetime.now()
        
        c.execute(
            'INSERT INTO messages (session_id, role, content, sources, timestamp) VALUES (?, ?, ?, ?, ?)',
            (session_id, role, content, sources_json, now)
        )
        
        # Update session timestamp
        c.execute('UPDATE sessions SET updated_at = ? WHERE id = ?', (now, session_id))
        
        conn.commit()
        conn.close()

    def get_messages(self, session_id):
        """Retrieves all messages for a session."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT role, content, sources FROM messages WHERE session_id = ? ORDER BY timestamp', (session_id,))
        rows = c.fetchall()
        conn.close()
        
        messages = []
        for row in rows:
            msg = {
                "role": row[0],
                "content": row[1]
            }
            if row[2]:
                try:
                    msg["sources"] = json.loads(row[2])
                except:
                    msg["sources"] = []
            messages.append(msg)
            
        return messages

    def list_sessions(self):
        """Lists all sessions ordered by recent activity."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT id, title, updated_at FROM sessions ORDER BY updated_at DESC')
        rows = c.fetchall()
        conn.close()
        
        return [{"id": r[0], "title": r[1], "updated_at": r[2]} for r in rows]

    def delete_session(self, session_id):
        """Deletes a session and its messages."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('DELETE FROM messages WHERE session_id = ?', (session_id,))
        c.execute('DELETE FROM sessions WHERE id = ?', (session_id,))
        conn.commit()
        conn.close()
