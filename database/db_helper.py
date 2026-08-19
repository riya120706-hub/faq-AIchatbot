import sqlite3
import os
import json
from werkzeug.security import generate_password_hash

DB_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DB_DIR, "chatbot.db")
SEED_JSON_PATH = os.path.join(os.path.dirname(DB_DIR), "data", "faqs.json")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(DB_DIR, exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create faqs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS faqs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            category TEXT DEFAULT 'General',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Create chat_history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            user_question TEXT NOT NULL,
            bot_response TEXT NOT NULL,
            similarity_score REAL DEFAULT 0.0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')

    conn.commit()

    # Seed Default Users if empty
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        admin_pass = generate_password_hash("admin123")
        student_pass = generate_password_hash("student123")
        cursor.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ("Admin User", "admin@university.edu", admin_pass, "admin")
        )
        cursor.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ("Alex Morgan", "student@university.edu", student_pass, "user")
        )
        conn.commit()

    # Seed FAQs if empty
    cursor.execute("SELECT COUNT(*) FROM faqs")
    if cursor.fetchone()[0] == 0 and os.path.exists(SEED_JSON_PATH):
        with open(SEED_JSON_PATH, 'r', encoding='utf-8') as f:
            faqs_data = json.load(f)
            for item in faqs_data:
                cursor.execute(
                    "INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)",
                    (item["question"], item["answer"], item.get("category", "General"))
                )
        conn.commit()

    conn.close()

# Database Helper Functions

def get_user_by_email(email):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return user

def get_user_by_id(user_id):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return user

def create_user(name, email, password, role='user'):
    conn = get_db_connection()
    pw_hash = generate_password_hash(password)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (name, email, pw_hash, role)
        )
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()
        return new_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def get_all_faqs():
    conn = get_db_connection()
    faqs = conn.execute("SELECT * FROM faqs ORDER BY id DESC").fetchall()
    conn.close()
    return faqs

def get_faq_by_id(faq_id):
    conn = get_db_connection()
    faq = conn.execute("SELECT * FROM faqs WHERE id = ?", (faq_id,)).fetchone()
    conn.close()
    return faq

def add_faq(question, answer, category="General"):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)",
        (question, answer, category)
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id

def update_faq(faq_id, question, answer, category="General"):
    conn = get_db_connection()
    conn.execute(
        "UPDATE faqs SET question = ?, answer = ?, category = ? WHERE id = ?",
        (question, answer, category, faq_id)
    )
    conn.commit()
    conn.close()
    return True

def delete_faq(faq_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM faqs WHERE id = ?", (faq_id,))
    conn.commit()
    conn.close()
    return True

def save_chat_history(user_id, user_question, bot_response, similarity_score):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO chat_history (user_id, user_question, bot_response, similarity_score) VALUES (?, ?, ?, ?)",
        (user_id, user_question, bot_response, similarity_score)
    )
    conn.commit()
    history_id = cursor.lastrowid
    conn.close()
    return history_id

def get_user_chat_history(user_id):
    conn = get_db_connection()
    history = conn.execute(
        "SELECT * FROM chat_history WHERE user_id = ? ORDER BY timestamp DESC", (user_id,)
    ).fetchall()
    conn.close()
    return history

def clear_user_chat_history(user_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM chat_history WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()
    return True
