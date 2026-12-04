README.md - Cinema Tickets Project
# Cinema Tickets - Full Stack Booking System

A production-ready cinema ticket booking application with concurrent seat selection, JWT authentication, role-based access control, and containerized deployment.

## 🎬 Key Features

- **Concurrent Seat Booking**: MySQL InnoDB row-level locking prevents double-booking race conditions using SELECT FOR UPDATE
- **JWT Authentication**: Stateless token-based auth with three access tiers (guest, customer, staff)
- **Customer Discounts**: Registered customers receive 15% discount on ticket purchases
- **Interactive Seat Selection**: Visual grid UI with real-time availability and sold-out detection
- **Admin Panel**: Staff can manage movies, showtimes, screens, and view all bookings
- **Guest Bookings**: Anonymous users can book and cancel by reference code without an account
- **RESTful API**: 20+ endpoints with comprehensive error handling
- **One-Command Deployment**: Full Docker Compose setup (MySQL, Flask, nginx, React)

## 🛠 Tech Stack

**Backend:**
- Python 3.12 with Flask
- MySQL 8.0 (InnoDB)
- PyMySQL for database connection
- JWT (HS256) for authentication
- PBKDF2-SHA256 password hashing

**Frontend:**
- React 18 with Vite
- React Router v6 for navigation
- CSS3 for styling
- Fetch API for HTTP requests

**DevOps:**
- Docker & Docker Compose
- Nginx reverse proxy
- Multi-stage Docker build (optimized image size)

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Git

### Run Locally (One Command)

```bash
git clone https://github.com/yourusername/cinema-tickets.git
cd cinema-tickets
docker-compose up --build
```

Then open: **http://localhost**

**Default Login:**
- Username: `admin`
- Password: `admin123`

**Guest Access:**
- No login needed - browse and book as guest at full price
- Cancel by providing reference code + customer name

## 📂 Project Structure

```
cinema-tickets/
├── server/                          # Flask backend
│   ├── app.py                      # Flask app initialization
│   ├── run.py                      # Entry point
│   ├── config.py                   # Configuration (dev/prod)
│   ├── db.py                       # Database connection
│   ├── requirements.txt            # Python dependencies
│   ├── routes/                     # API endpoints
│   │   ├── auth.py                # Login, register, verify token
│   │   ├── movies.py              # Movie CRUD
│   │   ├── screens.py             # Screen management
│   │   ├── showtimes.py           # Showtime CRUD + seat generation
│   │   └── bookings.py            # Booking, cancellation (concurrency logic)
│   ├── services/                  # Business logic
│   │   └── auth_service.py        # Password hashing, JWT encoding
│   ├── middleware/                # Request middleware
│   │   └── auth.py                # Token verification, role checking
│   ├── sql/                       # Database initialization
│   │   ├── 01_schema.sql          # Tables definition
│   │   ├── 02_seed.sql            # Sample data (movies, screens, showtimes)
│   │   └── 03_auth.sql            # Users table
│   ├── tests/                     # Integration tests
│   │   ├── conftest.py            # Pytest fixtures
│   │   ├── test_auth.py           # Authentication tests
│   │   ├── test_bookings.py       # Booking + concurrency tests
│   │   ├── test_movies.py         # Movie CRUD tests
│   │   └── test_showtimes.py      # Showtime tests
│   └── Dockerfile                 # Python 3.12 slim image
│
├── client/                         # React frontend
│   ├── src/
│   │   ├── App.jsx                # Main component, routing
│   │   ├── main.jsx               # React entry point
│   │   ├── components/            # Reusable components
│   │   │   ├── SeatMap.jsx        # Seat grid UI
│   │   │   ├── BookingForm.jsx    # Booking details form
│   │   │   ├── AdminPanel.jsx     # Staff dashboard
│   │   │   └── ...
│   │   ├── pages/                 # Page components (routed)
│   │   │   ├── BrowseMovies.jsx
│   │   │   ├── BookingPage.jsx
│   │   │   ├── AdminPage.jsx
│   │   │   └── ...
│   │   └── api.js                 # HTTP client wrapper
│   ├── public/                    # Static assets
│   ├── package.json               # Node dependencies
│   ├── vite.config.js             # Vite config (proxy to :5000)
│   ├── Dockerfile                 # Multi-stage build
│   └── nginx.conf                 # Vite dev server config
│
├── docker-compose.yml             # Service orchestration
├── .env.example                   # Template for environment variables
├── .gitignore                     # Git exclusions
├── README.md                      # This file
├── API.md                         # API documentation
├── ARCHITECTURE.md                # System design & concurrency explanation
├── DEVELOPMENT.md                 # Local development guide
└── LICENSE                        # MIT or Apache 2.0
```

## 📖 Documentation

- **[API.md](./API.md)** - Complete API endpoint reference with examples
- **[ARCHITECTURE.md](./ARCHITECTURE.md)** - System design, database schema, concurrency control deep dive
- **[DEVELOPMENT.md](./DEVELOPMENT.md)** - Local development setup and testing

## 🔒 Authentication

The API uses JWT (JSON Web Tokens) in the Authorization header:

```bash
curl -H "Authorization: Bearer YOUR_JWT_TOKEN" http://localhost/api/movies
```

Three access tiers:
- **Guest** (no token): Browse, book at full price, lookup bookings by reference
- **Customer** (token, role=customer): 15% discount, booking history
- **Staff** (token, role=staff): Full admin panel, manage all data

## 🧪 Running Tests

```bash
# Install dependencies
cd server
pip install -r requirements.txt

# Run all tests
pytest -v

# Run specific test file
pytest tests/test_bookings.py -v

# Run with coverage
pytest --cov=. tests/
```

Key test: `test_cannot_book_same_seat_twice` verifies concurrency control.

## 🏗 Architecture Highlights

### Concurrency Control (Flagship Feature)
When two users attempt to book the same seat simultaneously, MySQL row-level locking (SELECT FOR UPDATE) prevents double-booking:

1. Transaction A locks seat with FOR UPDATE
2. Transaction B waits for the lock
3. A creates ticket, commits, lock releases
4. B acquires lock, sees seat is now booked, returns 409 Conflict

This is pessimistic locking - ideal when conflicts are likely (high demand showtimes).

### Request Lifecycle
```
User clicks "Book" in React
  ↓
React sends POST /api/bookings with JWT header
  ↓
Nginx (port 80) receives request, proxies to Flask (port 5000)
  ↓
Flask middleware verifies JWT token
  ↓
Booking route opens MySQL connection
  ↓
SELECT ... FOR UPDATE locks the seat row
  ↓
Check seat status, calculate price with discount
  ↓
INSERT ticket, UPDATE seat status to 'booked'
  ↓
COMMIT transaction (lock released)
  ↓
Return 201 Created with booking reference
  ↓
React displays confirmation with reference code
```

## 🚢 Deployment

### Docker Compose (Recommended)

```bash
docker-compose up --build
```

Three containers start:
- **db**: MySQL 8.0 with auto-initialization
- **server**: Flask API on port 5000
- **client**: Nginx serving React on port 80

### Environment Variables

Copy `.env.example` to `.env` and configure:

```
FLASK_ENV=production
FLASK_SECRET_KEY=your-secret-key-here
JWT_SECRET=your-jwt-secret
MYSQL_ROOT_PASSWORD=root-password
MYSQL_DATABASE=cinema_tickets
MYSQL_USER=cinema_user
MYSQL_PASSWORD=cinema-password
```

## 📊 Database Schema

**Core Tables:**
- `movies` - Film titles, descriptions, ratings
- `screens` - Cinema screens with row/seat counts
- `showtimes` - Movie + Screen + DateTime combinations
- `seats` - Generated per showtime, tracks booking status
- `tickets` - Booked seats (bookings) with pricing
- `users` - Staff and registered customers

Relationships:
```
movies 1---* showtimes
screens 1---* showtimes
showtimes 1---* seats
showtimes 1---* tickets
users 1---* tickets (bookings made by user)
```

See [ARCHITECTURE.md](./ARCHITECTURE.md) for full schema with field definitions.

## 🎯 Known Limitations & Future Work

**Current Limitations:**
- No payment processing (proof of concept)
- No real-time updates (WebSocket needed for live seat changes)
- No rate limiting (vulnerable to spam booking)
- Connection per request (no pooling)

**Planned Features:**
1. Stripe payment integration
2. WebSocket with Socket.IO for real-time seat updates
3. Connection pooling with SQLAlchemy
4. GitHub Actions CI/CD pipeline
5. Rate limiting with Flask-Limiter
6. Password reset via email
7. Seat categories (VIP, standard, wheelchair accessible)
8. Advanced scheduling (recurring showtimes)

## 👨‍💻 Development

For local development setup (without Docker), see [DEVELOPMENT.md](./DEVELOPMENT.md).

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines.

## 📸 Screenshots

(Add 4-5 screenshots of key pages: home, seat selection, admin panel, booking confirmation)

## 📄 License

This project is licensed under the MIT License - see [LICENSE](./LICENSE) file for details.

## 👤 Author

Your Name - [GitHub](https://github.com/yourusername) | [Portfolio](https://yourportfolio.com)

## 🙏 Acknowledgments

- Flask documentation and best practices
- React Hooks and functional component patterns
- MySQL InnoDB locking documentation
- The open-source community

---

**Want to report a bug?** Open an issue.
**Have a feature request?** Open an issue.
**Found a security vulnerability?** Email instead of opening an issue.

