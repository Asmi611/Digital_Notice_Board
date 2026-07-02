📢 NoticeSphere — College Digital Notice Board

A clean, production-ready web app that centralizes all college announcements so students never miss important notices again.

## ✨ Features
- Student Board — Search, filter by category/date, sort notices
- Pinned Notices — Important notices always appear at the top
- Category Badges — Color-coded: Exam, Event, Holiday, Placement, General
- Admin Dashboard — Create, edit, delete, pin notices with stats
- File Attachments — Upload PDFs and images with notices
- Fully Responsive — Works on mobile, tablet, and desktop

## 🚀 Quick Setup

### 1. Install dependencies
```
cd digital-notice-board
pip install -r requirements.txt
```

### 2. Set admin credentials
Create a `.env` file (not committed to git) with:
```
ADMIN_USERNAME=your_username
ADMIN_PASSWORD=your_secure_password
```

### 3. Run the server
```
python app.py
```

### 4. Open in browser
```
http://localhost:5000
```

## 🔑 Admin Access
URL: `http://localhost:5000/admin/login`
Credentials are set via environment variables — see Quick Setup above.

## 📁 Project Structure
```
digital-notice-board/
├── app.py                   # Flask backend + API
├── database.db               # SQLite database (auto-created)
├── requirements.txt
├── README.md
├── templates/
│   ├── index.html            # Student notice board
│   ├── notice_detail.html    # Notice detail page
│   ├── admin_login.html      # Admin login
│   ├── admin_dashboard.html  # Admin dashboard
│   └── create_notice.html    # Create/edit form
└── static/
    ├── style.css              # All styles
    ├── script.js              # Frontend JS
    └── uploads/                # Uploaded attachments
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /notices | Get all notices (with filters) — JSON |
| GET | /notice/<id> | Get single notice (HTML by default, JSON if `Accept: application/json` or `?format=json`) |
| POST | /notice | Create notice (admin, JSON) |
| PUT | /notice/<id> | Update notice (admin, JSON) |
| DELETE | /notice/<id> | Delete notice (admin, JSON) |

### Query Parameters for GET /notices
- `search` — Full-text search
- `category` — Filter by category
- `date_from` — Filter from date (YYYY-MM-DD)
- `date_to` — Filter to date (YYYY-MM-DD)
- `sort` — `latest` or `oldest`

## 🏗️ Tech Stack
- **Backend:** Python Flask
- **Database:** SQLite
- **Frontend:** Vanilla HTML/CSS/JS
- **Fonts:** Syne + DM Sans (Google Fonts)
- **Icons:** Font Awesome 6
