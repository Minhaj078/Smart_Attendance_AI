# 🎓 Smart AI Attendance System

A minimal, impressive Django + HTML/CSS/JS attendance management system with **AI face recognition**.

---

## 📁 Project Structure

```
smart_attendance/
│
├── manage.py
├── requirements.txt
├── db.sqlite3             ← auto-created on first run
│
├── media/
│   └── faces/             ← student face images (uploaded via admin)
│
└── backend/
    ├── settings.py
    ├── urls.py
    ├── views.py
    ├── models.py
    ├── admin.py
    ├── apps.py
    ├── wsgi.py
    │
    ├── ai/
    │   └── face_ai.py     ← AI face recognition engine
    │
    ├── migrations/
    │   └── 0001_initial.py
    │
    └── templates/
        ├── login.html
        ├── dashboard.html
        ├── attendance.html
        └── result.html
```

---

## ⚡ Quick Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

> **Note:** `face-recognition` requires `dlib`. On some systems:
> ```bash
> pip install cmake dlib face-recognition
> ```

### 2. Migrate database
```bash
python manage.py migrate
```

### 3. Create superuser (admin login)
```bash
python manage.py createsuperuser
```

### 4. Run the server
```bash
python manage.py runserver
```

Visit → **http://127.0.0.1:8000**

---

## 🔧 Admin Setup (Add Data)

Go to **http://127.0.0.1:8000/admin/** and add:

1. **ClassRoom** → e.g. `CSE-3A`, department `CSE`, year `3`
2. **Faculty** → link to your Django user
3. **Subject** → linked to a classroom
4. **Students** → with roll number, classroom, and **face image** for AI recognition

---

## 🤖 AI Face Recognition

- Upload a clear face photo for each student in the Admin panel (Student → face_image)
- On the Attendance page, select **AI Camera** mode
- Click **Detect Faces** — AI auto-marks present/absent
- Uses `face_recognition` library (dlib-based, runs locally, no API needed)

---

## 🎨 Features

| Feature | Detail |
|---|---|
| Auth | Django session auth |
| Manual Attendance | Toggle switches per student |
| AI Camera | Face detection via webcam |
| Dashboard | Live stats (present/absent/rate) |
| Admin | Full CRUD for all models |
| DB | SQLite (zero config) |

---

## 📦 Tech Stack

- **Backend:** Django 4.x
- **Frontend:** Pure HTML + CSS + Vanilla JS (no frameworks)
- **AI:** `face_recognition` (dlib) + OpenCV
- **Database:** SQLite
