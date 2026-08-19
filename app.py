import os
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify
)
from werkzeug.security import check_password_hash

from database.db_helper import (
    init_db, get_user_by_email, create_user, get_user_by_id,
    get_all_faqs, add_faq, update_faq, delete_faq,
    save_chat_history, get_user_chat_history, clear_user_chat_history
)
from chatbot.similarity import faq_engine

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "university_faq_ai_secret_key_2026")

# Initialize database tables and seed data on startup
with app.app_context():
    init_db()
    faq_engine.reload()

# Authentication Decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash("Access denied: Admin privileges required.", "danger")
            return redirect(url_for('chat'))
        return f(*args, **kwargs)
    return decorated_function

# Routes

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('chat'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validation
        if not name or not email or not password or not confirm_password:
            flash("All fields are required.", "danger")
            return render_template('register.html')

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('register.html')

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template('register.html')

        existing_user = get_user_by_email(email)
        if existing_user:
            flash("An account with this email already exists.", "danger")
            return render_template('register.html')

        # Create user
        user_id = create_user(name, email, password, role='user')
        if user_id:
            flash("Registration successful! Please log in with your credentials.", "success")
            return redirect(url_for('login'))
        else:
            flash("Failed to create account. Please try again.", "danger")

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('chat'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash("Please fill in both email and password.", "danger")
            return render_template('login.html')

        user = get_user_by_email(email)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['role'] = user['role']

            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for('chat'))
        else:
            flash("Invalid email or password. Please try again.", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for('index'))

@app.route('/chat')
@login_required
def chat():
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
@login_required
def api_chat():
    data = request.get_json() or {}
    user_question = data.get('question', '').strip()

    if not user_question:
        return jsonify({
            "status": "error",
            "message": "Question cannot be empty."
        }), 400

    # Process question with NLP similarity engine
    result = faq_engine.get_answer(user_question)

    # Save to chat history
    save_chat_history(
        user_id=session['user_id'],
        user_question=user_question,
        bot_response=result['answer'],
        similarity_score=result['confidence']
    )

    return jsonify({
        "status": "success",
        "question": user_question,
        "answer": result['answer'],
        "confidence": result['confidence'],
        "matched_question": result['matched_question'],
        "is_fallback": result['is_fallback']
    })

@app.route('/history')
@login_required
def history():
    history_records = get_user_chat_history(session['user_id'])
    return render_template('history.html', history=history_records)

@app.route('/history/clear', methods=['POST'])
@login_required
def clear_history():
    clear_user_chat_history(session['user_id'])
    flash("Your chat history has been cleared.", "success")
    return redirect(url_for('history'))

# Admin FAQ Management Routes

@app.route('/admin/faqs')
@admin_required
def admin_faqs():
    faqs = get_all_faqs()
    return render_template('admin_faqs.html', faqs=faqs)

@app.route('/admin/faqs/add', methods=['POST'])
@admin_required
def admin_add_faq():
    category = request.form.get('category', 'General').strip()
    question = request.form.get('question', '').strip()
    answer = request.form.get('answer', '').strip()

    if not question or not answer:
        flash("Question and answer cannot be empty.", "danger")
        return redirect(url_for('admin_faqs'))

    add_faq(question, answer, category)
    faq_engine.reload() # Reload TF-IDF engine dynamically
    flash("FAQ entry added successfully. Engine re-indexed!", "success")
    return redirect(url_for('admin_faqs'))

@app.route('/admin/faqs/<int:faq_id>/edit', methods=['POST'])
@admin_required
def admin_edit_faq(faq_id):
    category = request.form.get('category', 'General').strip()
    question = request.form.get('question', '').strip()
    answer = request.form.get('answer', '').strip()

    if not question or not answer:
        flash("Question and answer cannot be empty.", "danger")
        return redirect(url_for('admin_faqs'))

    update_faq(faq_id, question, answer, category)
    faq_engine.reload() # Reload TF-IDF engine dynamically
    flash("FAQ entry updated successfully. Engine re-indexed!", "success")
    return redirect(url_for('admin_faqs'))

@app.route('/admin/faqs/<int:faq_id>/delete', methods=['POST'])
@admin_required
def admin_delete_faq(faq_id):
    delete_faq(faq_id)
    faq_engine.reload() # Reload TF-IDF engine dynamically
    flash("FAQ entry deleted successfully. Engine re-indexed!", "info")
    return redirect(url_for('admin_faqs'))

# Error Handlers

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

if __name__ == '__main__':
    print("Starting FAQ Chatbot Web Application...")
    print("Default Admin Credentials: admin@university.edu / admin123")
    print("Default Student Credentials: student@university.edu / student123")
    app.run(host='127.0.0.1', port=5000, debug=True)
