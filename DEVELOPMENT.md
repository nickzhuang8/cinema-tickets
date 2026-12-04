DEVELOPMENT.md - Local Development Setup
# Cinema Tickets - Local Development Guide

This guide walks you through setting up Cinema Tickets for local development without Docker.

## Prerequisites

**Required:**
- Python 3.12+ (download from python.org)
- Node.js 18+ (download from nodejs.org)
- MySQL 8.0+ (download from mysql.com or use Homebrew)
- Git

**Optional:**
- Visual Studio Code or PyCharm for IDE
- Postman or Insomnia for API testing
- MySQL Workbench for database GUI

---

## Backend Setup (Flask + Python)

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/cinema-tickets.git
cd cinema-tickets
```

### 2. Create Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

After activation, your terminal prompt should show `(venv)`.

### 3. Install Python Dependencies

```bash
cd server
pip install -r requirements.txt
```

**Key packages installed:**
- Flask: Web framework
- PyMySQL: MySQL driver
- PyJWT: JWT token handling
- python-dotenv: Environment variable loading
- pytest: Testing framework
- Flask-CORS: Cross-origin requests

### 4. Create Environment File

```bash
# In server/ directory
cp .env.example .env
```

Edit `.env` with your local MySQL credentials:

```
FLASK_ENV=development
FLASK_SECRET_KEY=dev-secret-key-change-in-production
JWT_SECRET=jwt-secret-key-change-in-production
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=cinema_tickets
```

### 5. Create MySQL Database

**Option A: Using MySQL CLI**

```bash
mysql -u root -p
# Enter your MySQL password when prompted

# In MySQL shell:
CREATE DATABASE cinema_tickets;
CREATE USER 'cinema_user'@'localhost' IDENTIFIED BY 'cinema_password';
GRANT ALL PRIVILEGES ON cinema_tickets.* TO 'cinema_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

**Option B: Using MySQL Workbench**
1. Open MySQL Workbench
2. Click "+" to create new schema
3. Schema name: `cinema_tickets`
4. Click "Apply"

### 6. Initialize Database Schema

```bash
# From server/ directory
mysql -u cinema_user -p cinema_tickets < sql/01_schema.sql
mysql -u cinema_user -p cinema_tickets < sql/02_seed.sql
mysql -u cinema_user -p cinema_tickets < sql/03_auth.sql
```

**What these files do:**
- `01_schema.sql`: Creates tables (movies, screens, showtimes, seats, tickets, users)
- `02_seed.sql`: Inserts sample data (10 movies, 3 screens, 20 showtimes)
- `03_auth.sql`: Creates default admin user (username: admin, password: admin123)

Verify tables were created:

```bash
mysql -u cinema_user -p cinema_tickets -e "SHOW TABLES;"
```

Should show: `movies`, `screens`, `showtimes`, `seats`, `tickets`, `users`, `seat_tickets`

### 7. Run Flask Development Server

```bash
# From server/ directory (with venv activated)
python run.py
```

Expected output:

```
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
 * Restarting with reloader
```

The API is now accessible at: **http://localhost:5000**

Test it:

```bash
curl http://localhost:5000/api/movies
```

You should receive JSON with the seeded movies.

---

## Frontend Setup (React + Node.js)

### 1. Install Node Dependencies

```bash
# From cinema-tickets/client directory
npm install
```

This reads `package.json` and installs all dependencies to `node_modules/`.

**Key packages installed:**
- react: UI library
- react-router-dom: Client-side routing
- vite: Build tool and dev server

### 2. Create .env File (Optional)

```bash
# In client/ directory
cp .env.example .env
```

Edit `.env`:

```
VITE_API_URL=http://localhost:5000/api
```

(This is optional - Vite dev server proxies to :5000 automatically)

### 3. Start Development Server

```bash
# From client/ directory
npm run dev
```

Expected output:

```
  VITE v4.0.0  ready in 234 ms

  ➜  Local:   http://localhost:5173/
  ➜  Press h to show help
```

The frontend is now accessible at: **http://localhost:5173**

### 4. Test Frontend Connection to Backend

Open http://localhost:5173 in your browser. You should see:
- Home page with movie listings
- Clicking a movie should load showtimes
- Login button in header

If you see an error about connecting to API, check:
1. Flask backend is running on http://localhost:5000
2. CORS headers are configured correctly
3. Browser console (F12) for detailed error messages

---

## Running Tests

### Backend Tests (pytest)

```bash
# From server/ directory (with venv activated)

# Run all tests
pytest -v

# Run specific test file
pytest tests/test_bookings.py -v

# Run specific test function
pytest tests/test_bookings.py::test_cannot_book_same_seat_twice -v

# Run with coverage report
pytest --cov=. --cov-report=html tests/

# Run only fast tests (exclude slow ones)
pytest -m "not slow" -v
```

**Test Structure:**

```
server/tests/
├── conftest.py           # Pytest fixtures (setup/teardown)
├── test_auth.py          # Authentication tests
├── test_bookings.py      # Booking + concurrency tests
├── test_movies.py        # Movie CRUD tests
└── test_showtimes.py     # Showtime tests
```

**Key fixture:** `staff_token`, `customer_token` - these automatically create users and return JWT tokens for testing.

### Frontend Tests (Vitest - Optional)

```bash
# From client/ directory

# Run all tests
npm run test

# Run tests in watch mode (reruns on file change)
npm run test:watch
```

---

## Project Structure

### Backend (`server/`)

```
server/
├── run.py                # Entry point (creates Flask app, starts server)
├── app.py                # Flask app initialization, middleware setup
├── config.py             # Config class (dev/production settings)
├── db.py                 # get_connection() function
├── requirements.txt      # Python package list
│
├── routes/               # API endpoint handlers
│   ├── auth.py          # /auth/login, /auth/register, /auth/verify
│   ├── movies.py        # /movies (GET, POST, PUT, DELETE)
│   ├── screens.py       # /screens (GET, POST)
│   ├── showtimes.py     # /showtimes (GET, POST)
│   └── bookings.py      # /bookings (POST, GET, DELETE)
│
├── services/            # Business logic
│   └── auth_service.py  # Password hashing, JWT generation
│
├── middleware/          # Request middleware
│   └── auth.py         # Token verification, role checking
│
├── sql/                 # Database initialization scripts
│   ├── 01_schema.sql   # CREATE TABLE statements
│   ├── 02_seed.sql     # INSERT sample data
│   └── 03_auth.sql     # CREATE users table + admin user
│
├── tests/              # Pytest test suite
│   ├── conftest.py    # Fixtures for all tests
│   ├── test_auth.py
│   ├── test_bookings.py
│   ├── test_movies.py
│   └── test_showtimes.py
│
└── Dockerfile
```

### Frontend (`client/`)

```
client/
├── src/
│   ├── App.jsx            # Root component, React Router setup
│   ├── main.jsx           # Entry point (mounts React to DOM)
│   │
│   ├── components/        # Reusable UI components
│   │   ├── SeatMap.jsx
│   │   ├── BookingForm.jsx
│   │   ├── AdminPanel.jsx
│   │   ├── Header.jsx
│   │   └── ...
│   │
│   ├── pages/             # Page components (routed)
│   │   ├── BrowseMovies.jsx
│   │   ├── BookingPage.jsx
│   │   ├── AdminPage.jsx
│   │   ├── LoginPage.jsx
│   │   └── ...
│   │
│   ├── api.js             # HTTP client wrapper
│   ├── styles/            # CSS files
│   └── assets/            # Images, icons
│
├── package.json
├── vite.config.js         # Vite configuration
├── nginx.conf             # nginx config (dev server)
├── Dockerfile             # Multi-stage build
├── .env.example
└── public/                # Static files
```

---

## Common Development Tasks

### Add a New API Endpoint

1. **Create route function** in `server/routes/feature.py`:

```python
from flask import Blueprint, request, jsonify, g
from server.middleware.auth import require_auth

bp = Blueprint('feature', __name__, url_prefix='/api/feature')

@bp.route('', methods=['GET'])
@require_auth  # If authentication required
def get_features():
    # Implementation here
    return jsonify([])
```

2. **Register blueprint** in `server/app.py`:

```python
from server.routes import feature
app.register_blueprint(feature.bp)
```

3. **Test it**:

```bash
curl http://localhost:5000/api/feature
```

### Add a New React Component

1. **Create component** in `client/src/components/NewFeature.jsx`:

```jsx
export default function NewFeature() {
  return <div>New Feature</div>;
}
```

2. **Use in a page** in `client/src/pages/SomePage.jsx`:

```jsx
import NewFeature from '../components/NewFeature';

export default function SomePage() {
  return (
    <div>
      <NewFeature />
    </div>
  );
}
```

3. **Hot reload** automatically applies changes (save file, check browser)

### Debug Database Queries

Add print statements in route handlers:

```python
@bp.route('/movies', methods=['GET'])
def get_movies():
    conn = get_connection()
    with conn.cursor() as cur:
        query = 'SELECT * FROM movies WHERE is_active = TRUE'
        print(f"[SQL] {query}")  # Print the query
        cur.execute(query)
        result = cur.fetchall()
        print(f"[RESULT] {result}")  # Print the result
    conn.close()
    return jsonify(result)
```

Or use MySQL Workbench to execute queries directly:

1. Open MySQL Workbench
2. Create new query tab
3. Type: `SELECT * FROM seats WHERE status = 'booked';`
4. Click Execute (Ctrl+Enter)

### Monitor Logs

**Backend logs** (Flask):
```bash
# Already printing to console in development
# Check terminal where you ran `python run.py`
```

**Frontend logs** (React):
```bash
# Open browser console (F12)
# Check the Console tab for errors/logs
# React DevTools browser extension helps with debugging
```

---

## Troubleshooting

### "Connection refused" - MySQL

**Problem:** `pymysql.err.OperationalError: (2003, "Can't connect to MySQL server")`

**Solutions:**
1. Check MySQL is running:
   ```bash
   # macOS
   brew services list

   # Windows
   services.msc → find MySQL service

   # Linux
   systemctl status mysql
   ```

2. Verify `.env` has correct credentials

3. Test connection manually:
   ```bash
   mysql -h localhost -u cinema_user -p cinema_tickets
   ```

---

### "Module not found" - Python

**Problem:** `ModuleNotFoundError: No module named 'flask'`

**Solution:**
1. Ensure virtual environment is activated (see `(venv)` in prompt)
2. Run: `pip install -r server/requirements.txt`

---

### "Port 5000 already in use"

**Problem:** Flask won't start, says port 5000 is in use

**Solution:**
```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>

# Or change port in run.py
app.run(port=5001)
```

---

### "Cannot find module" - Node.js

**Problem:** `Error: Cannot find module 'react'`

**Solution:**
1. Ensure you're in `client/` directory
2. Run: `npm install`
3. Clear npm cache: `npm cache clean --force`

---

### Frontend can't reach backend API

**Problem:** `GET /api/movies → 404 or connection refused`

**Solution:**
1. Ensure Flask is running: `python run.py` in another terminal
2. Check CORS headers - frontend on port 3000/5173 must be allowed by Flask
3. Verify `vite.config.js` has proxy configured for `/api/`
4. Clear browser cache (Ctrl+Shift+Del)

---

## Environment Variables Reference

### Backend (server/.env)

| Variable | Purpose | Example |
|----------|---------|---------|
| `FLASK_ENV` | Dev/prod mode | `development` |
| `FLASK_SECRET_KEY` | Session encryption | `dev-key-123` |
| `JWT_SECRET` | JWT signing key | `jwt-secret-456` |
| `MYSQL_HOST` | Database hostname | `localhost` |
| `MYSQL_PORT` | Database port | `3306` |
| `MYSQL_USER` | Database username | `cinema_user` |
| `MYSQL_PASSWORD` | Database password | `cinema_password` |
| `MYSQL_DATABASE` | Database name | `cinema_tickets` |

### Frontend (client/.env)

| Variable | Purpose | Example |
|----------|---------|---------|
| `VITE_API_URL` | API base URL | `http://localhost:5000/api` |

---

## Running the Full Stack

**Terminal 1 (Backend):**
```bash
cd server
source venv/bin/activate
python run.py
```

**Terminal 2 (Frontend):**
```bash
cd client
npm run dev
```

**Terminal 3 (Optional - MySQL management):**
```bash
# Monitor database
mysql -u cinema_user -p cinema_tickets

# Or use MySQL Workbench GUI
```

Now visit: **http://localhost:5173**

---

## Git Workflow

### Create a feature branch

```bash
git checkout -b feature/seat-category

# Make changes...

git add .
git commit -m "Add VIP seat category"
git push origin feature/seat-category
```

### Create a pull request

On GitHub:
1. Click "Compare & pull request"
2. Write description
3. Request review
4. Merge when approved

### Useful git commands

```bash
# See changes
git status
git diff

# Undo last commit (if not pushed)
git reset --soft HEAD~1

# Delete branch
git branch -d feature/old-feature

# Clean up local tracking branches
git fetch --prune
```

---

## Performance Testing

### Load Testing (with Apache Bench)

```bash
# Install (macOS)
brew install httpd  # includes ab

# Install (Ubuntu)
apt-get install apache2-utils

# Simple load test
ab -n 100 -c 10 http://localhost:5000/api/movies

# -n 100: Total requests
# -c 10: Concurrent requests
```

### Database Query Performance

Enable MySQL query logging:

```bash
# In MySQL shell
SET GLOBAL general_log = 'ON';
SET GLOBAL log_output = 'TABLE';

# View logged queries
SELECT * FROM mysql.general_log ORDER BY event_time DESC LIMIT 50;

# Turn off (verbose)
SET GLOBAL general_log = 'OFF';
```

---

## Useful Development Tools

### Python
- `ipython` - Better Python REPL (`pip install ipython`)
- `flask shell` - Flask context shell (`python -c "from app import app; app.app_context().push()"`)

### Node.js
- Redux DevTools browser extension for state debugging
- React DevTools browser extension

### Database
- MySQL Workbench (GUI for MySQL)
- DBeaver (universal SQL IDE)

### API Testing
- Postman (GUI, collections, documentation)
- Insomnia (lightweight alternative)
- curl (command line)

---

## Next Steps

1. ✅ Set up backend and frontend
2. ✅ Run tests to verify setup
3. ✅ Explore the codebase
4. 📝 Read the [API.md](./API.md) to understand endpoints
5. 🏗️ Read [ARCHITECTURE.md](./ARCHITECTURE.md) to understand system design
6. 🛠️ Make a small change and test it
7. 📦 When ready, see [docker-compose.yml](./docker-compose.yml) for production deployment

