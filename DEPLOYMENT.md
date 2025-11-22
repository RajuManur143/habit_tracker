# Habit Tracker - Deployment Guide

## Quick Start (Development)

1. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

2. **Run locally:**
   ```
   python appraju.py
   ```
   The app will run at `http://localhost:5000` with debug mode enabled.

## Production Deployment

### Prerequisites
- Python 3.8+
- pip or conda

### Step 1: Prepare Environment
1. Clone/download the repository
2. Create a `.env` file from `.env.example`:
   ```
   cp .env.example .env
   ```
3. Edit `.env` and set:
   - `DEBUG=False` (critical for production)
   - `FLASK_ENV=production`
   - `PORT=5000` (or your desired port)

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Initialize Database (First Time Only)
```bash
python -c "from appraju import app, db; app.app_context().push(); db.create_all(); print('Database created!')"
```

### Step 4: Run with Production WSGI Server

**Option A: Using Gunicorn (Recommended)**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 appraju:app
```

**Option B: Using Waitress (Windows-Friendly)**
```bash
pip install waitress
waitress-serve --port=5000 appraju:app
```

**Option C: Built-in Flask Server (Development Only)**
```bash
python appraju.py
```

### Step 5: Deploy to Cloud

**Heroku Example:**
1. Create `Procfile`:
   ```
   web: gunicorn appraju:app
   ```
2. Deploy:
   ```
   git push heroku main
   ```

**PythonAnywhere / Other Hosting:**
- Upload files to server
- Create virtual environment
- Install requirements: `pip install -r requirements.txt`
- Configure WSGI pointing to `appraju:app`
- Set environment variables in hosting control panel

## Important Notes

✅ **What's Production Ready:**
- Debug mode disabled via environment variable
- Database configured and working
- All dependencies listed in requirements.txt
- Error handling in place

⚠️ **For Higher Traffic:**
- Consider PostgreSQL instead of SQLite
- Add caching (Redis)
- Set up monitoring/logging
- Use a proper WSGI server (Gunicorn, uWSGI, etc.)

## File Structure
```
claudcodetracker/
├── appraju.py           # Main Flask app
├── requirements.txt     # Python dependencies
├── .env.example        # Environment template (copy to .env)
├── .env                # Environment variables (create from .env.example)
├── habits.db           # SQLite database (auto-created)
└── instance/           # Instance folder
```

## Testing Deployment Locally

1. Create `.env`:
   ```
   DEBUG=False
   FLASK_ENV=production
   ```

2. Run with gunicorn:
   ```
   pip install gunicorn
   gunicorn -w 1 -b 127.0.0.1:5000 appraju:app
   ```

3. Visit `http://127.0.0.1:5000`

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Database not found | Run: `python -c "from appraju import app, db; app.app_context().push(); db.create_all()"` |
| Port already in use | Change PORT in `.env` or kill process on port 5000 |
| Module not found | Run: `pip install -r requirements.txt` |
| Debug mode still on | Check `.env` file has `DEBUG=False` |

---
**Ready to deploy!** Follow the steps above for your hosting platform.
