from flask import Flask, render_template, request, jsonify, redirect, url_for, session, send_from_directory
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'noticeboard_secret_2024'

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            is_pinned INTEGER DEFAULT 0,
            attachment_url TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    # Seed sample data if empty
    count = conn.execute('SELECT COUNT(*) FROM notices').fetchone()[0]
    if count == 0:
        samples = [
            ('End Semester Examinations Schedule', 'The end semester examinations for all departments will commence from December 15, 2024. Students are advised to check their respective department notice boards for detailed timetables. Hall tickets will be distributed one week prior to exams.', '2024-12-01', 'Exam', 1, None),
            ('Annual Tech Fest - TechVerse 2024', 'We are thrilled to announce TechVerse 2024, our annual technology festival. Register now for hackathons, robotics competitions, coding contests, and more. Last date to register is November 30. Prizes worth ₹2 lakhs to be won!', '2024-11-20', 'Event', 1, None),
            ('Diwali Holiday Notice', 'The college will remain closed from November 12 to November 16 on account of Diwali celebrations. All students and staff are wished a happy and prosperous Diwali.', '2024-11-10', 'Holiday', 0, None),
            ('Campus Placement Drive - Infosys', 'Infosys will be conducting a campus placement drive on December 5, 2024. Eligible branches: CSE, IT, ECE. Minimum CGPA: 6.5. Register on the placement portal before November 28.', '2024-11-18', 'Placement', 1, None),
            ('Library Book Return Reminder', 'All students who have borrowed books from the central library are reminded to return them before November 30 to avoid late fees. The library will be open from 9 AM to 5 PM on weekdays.', '2024-11-15', 'General', 0, None),
            ('Sports Day Registration Open', 'Annual Sports Day will be held on December 20, 2024. Students can register for athletics, cricket, football, basketball, and badminton. Registration closes December 10.', '2024-11-22', 'Event', 0, None),
            ('Mid-Semester Results Declared', 'Mid-semester examination results have been declared on the student portal. Students can log in with their enrollment number to view their results. For discrepancies, contact your respective department within 7 days.', '2024-11-25', 'Exam', 0, None),
            ('TCS NQT Registration Open', 'TCS National Qualifier Test (NQT) registrations are now open for 2025 batch. Eligible branches: All engineering departments. Last date to register: December 10, 2024. Visit the placement portal to apply.', '2024-11-28', 'Placement', 0, None),
        ]
        for s in samples:
            conn.execute(
                'INSERT INTO notices (title, description, date, category, is_pinned, attachment_url) VALUES (?,?,?,?,?,?)',
                s
            )
    conn.commit()
    conn.close()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ─── Pages ────────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/notice/<int:notice_id>', methods=['GET', 'PUT', 'DELETE'])
def notice_detail(notice_id):
    """
    GET  /notice/<id>      → HTML page by default, JSON if requested
    PUT  /notice/<id>      → JSON API to update (admin only)
    DELETE /notice/<id>    → JSON API to delete (admin only)
    """
    if request.method == 'GET':
        conn = get_db()
        notice = conn.execute('SELECT * FROM notices WHERE id = ?', (notice_id,)).fetchone()
        conn.close()
        if not notice:
            if 'application/json' in request.accept_mimetypes:
                return jsonify({'error': 'Not found'}), 404
            return redirect(url_for('index'))

        # If client explicitly prefers JSON, return the notice as JSON
        wants_json = (
            request.args.get('format') == 'json'
            or request.accept_mimetypes['application/json']
            >= request.accept_mimetypes['text/html']
        )
        if wants_json:
            return jsonify(dict(notice))

        return render_template('notice_detail.html', notice=notice)

    # Below: JSON-only admin operations
    if not session.get('admin'):
        return jsonify({'error': 'Unauthorized'}), 401

    conn = get_db()

    if request.method == 'PUT':
        data = request.json or {}
        conn.execute(
            'UPDATE notices SET title=?, description=?, date=?, category=?, is_pinned=?, attachment_url=? WHERE id=?',
            (
                data['title'],
                data['description'],
                data['date'],
                data['category'],
                data.get('is_pinned', 0),
                data.get('attachment_url'),
                notice_id,
            ),
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True})

    # DELETE
    conn.execute('DELETE FROM notices WHERE id = ?', (notice_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        return render_template('admin_login.html', error='Invalid credentials')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    conn = get_db()
    notices = conn.execute('SELECT * FROM notices ORDER BY is_pinned DESC, date DESC').fetchall()
    conn.close()
    return render_template('admin_dashboard.html', notices=notices)

@app.route('/admin/notice/new', methods=['GET', 'POST'])
def create_notice():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        date = request.form.get('date')
        category = request.form.get('category')
        is_pinned = 1 if request.form.get('is_pinned') else 0
        attachment_url = None
        file = request.files.get('attachment')
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            attachment_url = f'/static/uploads/{filename}'
        conn = get_db()
        conn.execute(
            'INSERT INTO notices (title, description, date, category, is_pinned, attachment_url) VALUES (?,?,?,?,?,?)',
            (title, description, date, category, is_pinned, attachment_url)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('admin_dashboard'))
    return render_template('create_notice.html', notice=None)

@app.route('/admin/notice/edit/<int:notice_id>', methods=['GET', 'POST'])
def edit_notice(notice_id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    conn = get_db()
    notice = conn.execute('SELECT * FROM notices WHERE id = ?', (notice_id,)).fetchone()
    if not notice:
        conn.close()
        return redirect(url_for('admin_dashboard'))
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        date = request.form.get('date')
        category = request.form.get('category')
        is_pinned = 1 if request.form.get('is_pinned') else 0
        attachment_url = notice['attachment_url']
        file = request.files.get('attachment')
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            attachment_url = f'/static/uploads/{filename}'
        conn.execute(
            'UPDATE notices SET title=?, description=?, date=?, category=?, is_pinned=?, attachment_url=? WHERE id=?',
            (title, description, date, category, is_pinned, attachment_url, notice_id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('admin_dashboard'))
    conn.close()
    return render_template('create_notice.html', notice=notice)

@app.route('/admin/notice/delete/<int:notice_id>', methods=['POST'])
def delete_notice(notice_id):
    if not session.get('admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    conn = get_db()
    conn.execute('DELETE FROM notices WHERE id = ?', (notice_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# ─── API ──────────────────────────────────────────────────────────────────────

@app.route('/notices')
def api_notices():
    conn = get_db()
    query = 'SELECT * FROM notices WHERE 1=1'
    params = []
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    date_from = request.args.get('date_from', '').strip()
    date_to = request.args.get('date_to', '').strip()
    sort = request.args.get('sort', 'latest')

    if search:
        query += ' AND (title LIKE ? OR description LIKE ?)'
        params += [f'%{search}%', f'%{search}%']
    if category:
        query += ' AND category = ?'
        params.append(category)
    if date_from:
        query += ' AND date >= ?'
        params.append(date_from)
    if date_to:
        query += ' AND date <= ?'
        params.append(date_to)

    if sort == 'oldest':
        query += ' ORDER BY is_pinned DESC, date ASC'
    else:
        query += ' ORDER BY is_pinned DESC, date DESC'

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route('/notice', methods=['POST'])
def api_create_notice():
    if not session.get('admin'):
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.json
    conn = get_db()
    cur = conn.execute(
        'INSERT INTO notices (title, description, date, category, is_pinned, attachment_url) VALUES (?,?,?,?,?,?)',
        (data['title'], data['description'], data['date'], data['category'], data.get('is_pinned', 0), data.get('attachment_url'))
    )
    conn.commit()
    notice_id = cur.lastrowid
    conn.close()
    return jsonify({'id': notice_id}), 201

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    app.run(debug=True, port=5000)
