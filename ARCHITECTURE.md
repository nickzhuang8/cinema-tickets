ARCHITECTURE.md - Cinema Tickets System Design
# Cinema Tickets - Architecture & System Design

## System Overview

Cinema Tickets is a three-tier full-stack application:

```
┌─────────────────────────────────────────────────────┐
│  Presentation Layer (React Frontend)                │
│  - Interactive seat selection UI                    │
│  - Admin dashboard (staff only)                     │
│  - Login/register forms                             │
│  Runs on: http://localhost (port 80 via nginx)     │
└───────────────────┬─────────────────────────────────┘
                    │
                    │ HTTP/JSON (proxied by nginx)
                    │
┌───────────────────▼─────────────────────────────────┐
│  Application Layer (Flask API)                      │
│  - Business logic (booking, auth, pricing)          │
│  - Concurrency control (SELECT FOR UPDATE)          │
│  - JWT token validation                             │
│  - Database transactions                            │
│  Runs on: http://localhost:5000 (port 5000)        │
└───────────────────┬─────────────────────────────────┘
                    │
                    │ SQL (pymysql)
                    │
┌───────────────────▼─────────────────────────────────┐
│  Data Layer (MySQL 8.0)                             │
│  - InnoDB engine with row-level locking             │
│  - Relational schema (movies, showtimes, seats)     │
│  - ACID transactions                                │
│  Runs on: localhost:3306                            │
└─────────────────────────────────────────────────────┘
```

## Request Lifecycle - Seat Booking Example

```
1. USER CLICKS "BOOK NOW"
   ├─ React component processes click
   ├─ Validates selected seats in memory
   └─ Calls api.bookingPost({ showtime_id: 5, seat_ids: [1,3,5] })

2. REACT FRONTEND SENDS REQUEST
   ├─ POST /api/bookings
   ├─ Body: { showtime_id, seat_ids, customer_name, customer_email }
   ├─ Header: Authorization: Bearer {JWT_TOKEN}
   └─ Request goes to http://localhost/api/... (port 80)

3. NGINX RECEIVES REQUEST
   ├─ Acts as reverse proxy (from port 80)
   ├─ Matches /api/* pattern in nginx.conf
   ├─ Proxies to upstream Flask server (port 5000)
   └─ Forwards all headers including Authorization

4. FLASK SERVER RECEIVES REQUEST
   ├─ run.py has started Flask app on 0.0.0.0:5000
   ├─ app.before_request middleware triggers
   ├─ Middleware extracts JWT from Authorization header
   ├─ Verifies JWT signature using JWT_SECRET
   ├─ Sets g.user = { id, username, role } in request context
   ├─ OR if token invalid/missing, may abort(401) depending on route
   └─ Request passed to route handler

5. ROUTE HANDLER EXECUTION (bookings.py)
   ├─ @require_auth decorator checks g.user exists, returns 401 if not
   ├─ Parse JSON body:
   │  ├─ showtime_id (required, int)
   │  ├─ seat_ids (required, list of ints)
   │  ├─ customer_name (required, string)
   │  └─ customer_email (required, string)
   ├─ If any missing: return 400 Bad Request
   └─ Proceed to booking logic

6. BOOKING LOGIC - DATABASE LAYER
   ├─ Call get_connection() -> pymysql connection object
   ├─ Execute: SELECT * FROM showtimes WHERE id = %s FOR UPDATE
   │  ├─ This LOCKS the showtime row
   │  ├─ Checks if showtime exists and is not in past
   │  └─ If locked by another transaction, THIS TRANSACTION WAITS
   ├─ Execute: SELECT * FROM seats WHERE showtime_id = %s AND id IN (...) FOR UPDATE
   │  ├─ Locks ALL selected seat rows
   │  ├─ Fetches seat data (status, prices)
   │  └─ Another transaction booking same seats would wait here
   ├─ CONFLICT CHECK:
   │  └─ If any seat.status != 'available': return 409 Conflict
   ├─ CALCULATE PRICING:
   │  ├─ base_price = showtime.ticket_price * count(seats)
   │  ├─ if g.user and g.user.role == 'customer':
   │  │  ├─ discount_percent = 15
   │  │  └─ discount_amount = base_price * 0.15
   │  └─ total_price = base_price - discount_amount
   ├─ INSERT TICKET:
   │  └─ INSERT INTO tickets (user_id, showtime_id, total_price, ...)
   │     VALUES (%s, %s, %s, ...)
   │  └─ Get inserted ticket ID via cursor.lastrowid
   ├─ INSERT SEAT_TICKETS (many-to-many):
   │  └─ INSERT INTO seat_tickets (ticket_id, seat_id) for each seat
   ├─ UPDATE SEATS STATUS:
   │  └─ UPDATE seats SET status = 'booked' WHERE id IN (...)
   ├─ COMMIT TRANSACTION:
   │  └─ conn.commit() -> MySQL releases all locks, persists changes
   └─ Finally block: conn.close()

7. BOOKING SUCCESS - BUILD RESPONSE
   ├─ Generate reference code: TKT-{8 random alphanumeric chars}
   ├─ Build response object:
   │  ├─ reference_code
   │  ├─ seats_booked: ['A1', 'A3', 'A5']
   │  ├─ total_price: 34.60
   │  ├─ discount_percent, discount_amount
   │  └─ booking_timestamp
   ├─ Set HTTP status: 201 Created
   └─ Return JSON response

8. FLASK RETURNS RESPONSE
   ├─ Response headers: Content-Type: application/json
   ├─ Response body: JSON object from step 7
   └─ Passes through nginx (transparent)

9. NGINX RETURNS RESPONSE TO CLIENT
   ├─ Browser receives 201 response
   ├─ Receives JSON booking data
   └─ Connection closes

10. REACT RECEIVES RESPONSE
    ├─ api.bookingPost() promise resolves with response
    ├─ React state updates:
    │  ├─ bookingConfirmation = response
    │  ├─ isLoading = false
    │  └─ error = null
    ├─ Component re-renders with confirmation UI
    ├─ Displays: "Success! Reference: TKT-A7F9B2C1"
    ├─ Shows receipt: "3 seats, $34.60 (15% discount applied)"
    └─ User can print/email reference for cancellation
```

## Database Schema

### movies
```sql
CREATE TABLE movies (
  id INT PRIMARY KEY AUTO_INCREMENT,
  title VARCHAR(255) NOT NULL UNIQUE,
  genre VARCHAR(50),
  rating DECIMAL(2,1),
  description TEXT,
  release_date DATE,
  duration_minutes INT,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
**Indexes:** title, genre, is_active
**Rows:** Typically 50-100 films in catalog

---

### screens
```sql
CREATE TABLE screens (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL UNIQUE,
  rows INT NOT NULL,
  seats_per_row INT NOT NULL,
  total_seats INT GENERATED ALWAYS AS (rows * seats_per_row),
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
**Indexes:** name, is_active
**Rows:** Typically 3-5 screens per cinema

---

### showtimes
```sql
CREATE TABLE showtimes (
  id INT PRIMARY KEY AUTO_INCREMENT,
  movie_id INT NOT NULL,
  screen_id INT NOT NULL,
  showtime DATETIME NOT NULL,
  ticket_price DECIMAL(6,2) NOT NULL,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (movie_id) REFERENCES movies(id),
  FOREIGN KEY (screen_id) REFERENCES screens(id),
  CONSTRAINT unique_showtime UNIQUE (screen_id, showtime)
);
```
**Indexes:** movie_id, screen_id, showtime, is_active
**Rows:** Typically 50-200 per day for active cinema
**Key Constraint:** A screen cannot have two movies at the same time

---

### seats
```sql
CREATE TABLE seats (
  id INT PRIMARY KEY AUTO_INCREMENT,
  showtime_id INT NOT NULL,
  row INT NOT NULL,
  col INT NOT NULL,
  code VARCHAR(5) NOT NULL,
  status ENUM('available', 'booked') DEFAULT 'available',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (showtime_id) REFERENCES showtimes(id) ON DELETE CASCADE,
  CONSTRAINT unique_seat UNIQUE (showtime_id, code)
);
```
**Indexes:** showtime_id, status
**Rows:** 150 rows per showtime (10 rows × 15 seats)
**Code Format:** A1, A2, ..., J15 (letter = row, number = column)
**ON DELETE CASCADE:** When showtime deleted, all seats deleted automatically

---

### tickets (bookings)
```sql
CREATE TABLE tickets (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT,
  showtime_id INT NOT NULL,
  booking_reference VARCHAR(20) NOT NULL UNIQUE,
  base_price DECIMAL(8,2) NOT NULL,
  discount_percent DECIMAL(3,1) DEFAULT 0,
  discount_amount DECIMAL(8,2) DEFAULT 0,
  total_price DECIMAL(8,2) NOT NULL,
  customer_name VARCHAR(100) NOT NULL,
  customer_email VARCHAR(100) NOT NULL,
  booking_status ENUM('confirmed', 'cancelled') DEFAULT 'confirmed',
  booked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (showtime_id) REFERENCES showtimes(id),
  KEY (booking_reference)
);
```
**Indexes:** user_id, showtime_id, booking_reference, booking_status
**Rows:** Grows with each booking (thousands over time)
**Reference Format:** TKT-XXXXXXXX (8 random alphanumeric)

---

### seat_tickets (Many-to-Many)
```sql
CREATE TABLE seat_tickets (
  id INT PRIMARY KEY AUTO_INCREMENT,
  ticket_id INT NOT NULL,
  seat_id INT NOT NULL,
  FOREIGN KEY (ticket_id) REFERENCES tickets(id),
  FOREIGN KEY (seat_id) REFERENCES seats(id),
  UNIQUE KEY (ticket_id, seat_id)
);
```
**Purpose:** Links each booking (ticket) to its selected seats
**Example:** Booking 1 booked seats 1, 3, 5 (3 rows in this table)

---

### users
```sql
CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  email VARCHAR(100),
  role ENUM('customer', 'staff') DEFAULT 'customer',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
**Indexes:** username, email
**Rows:** Typically 10s to 100s (staff + registered customers)
**Password Hash:** PBKDF2-SHA256 format: {salt_hex}:{hash_hex}

---

## Entity Relationship Diagram

```
movies
  ├─ 1 ──→ * showtimes (FK: movie_id)
  │
  └─ N ──→ tickets (via showtimes)

screens
  └─ 1 ──→ * showtimes (FK: screen_id)
      └─ 1 ──→ * seats (FK: showtime_id)
      └─ 1 ──→ * tickets (FK: showtime_id)

showtimes
  ├─ 1 ──→ * seats (FK: showtime_id)
  ├─ 1 ──→ * tickets (FK: showtime_id)
  └─ 1 ──→ * movies (FK: movie_id)

seats
  └─ * ──→ 1 seat_tickets (FK: seat_id)
           └─ * ──→ 1 tickets (FK: ticket_id)

tickets (bookings)
  ├─ * ──→ 1 users (FK: user_id, nullable for guests)
  ├─ * ──→ 1 showtimes (FK: showtime_id)
  └─ 1 ──→ * seat_tickets (FK: ticket_id)

users
  └─ 1 ──→ * tickets (FK: user_id)
```

---

## Concurrency Control - Deep Dive

### The Double-Booking Problem

**Scenario:** Two staff members booking seat A1 for different customers simultaneously.

**Timeline without locking:**
```
Time  Transaction A                  Transaction B
────  ────────────────────────────  ────────────────────────────
T0    BEGIN TRANSACTION              BEGIN TRANSACTION
T1    SELECT seat A1 -> status=avail
T2                                   SELECT seat A1 -> status=avail
T3    INSERT ticket for Customer 1
T4                                   INSERT ticket for Customer 2
T5    UPDATE seats SET status='booked' WHERE id=A1
T6                                   UPDATE seats SET status='booked' WHERE id=A1
T7    COMMIT                         COMMIT
```

**Result:** Both transactions complete successfully. Seat A1 has two tickets (data corruption).

---

### Solution: Pessimistic Locking with SELECT FOR UPDATE

**Timeline WITH locking:**
```
Time  Transaction A                  Transaction B
────  ────────────────────────────  ────────────────────────────
T0    BEGIN TRANSACTION              BEGIN TRANSACTION
T1    SELECT seat A1 FROM seats
      WHERE id=1 FOR UPDATE
      ✓ LOCK ACQUIRED                WAITING FOR LOCK...
T2    Read A1 status = 'available'   STILL WAITING...
T3    INSERT ticket for Customer 1   STILL WAITING...
T4    UPDATE seats SET status=
      'booked' WHERE id=A1           STILL WAITING...
T5    COMMIT
      ✓ LOCK RELEASED                NOW CAN PROCEED
T6                                   SELECT seat A1 FROM seats
                                     WHERE id=1 FOR UPDATE
                                     ✓ LOCK ACQUIRED
T7                                   Read A1 status = 'booked'
T8                                   ✗ CONFLICT! Return 409
T9                                   ROLLBACK
```

**Result:** Transaction B sees that A1 is already booked and fails appropriately.

---

### Why Pessimistic Locking Here?

**Pessimistic Locking:** Lock first, then check
- Use when: Conflicts are LIKELY
- Cost: Lock wait times when high demand
- Benefit: No wasted computation on doomed transactions

**Optimistic Locking:** Check at save time, retry if conflict
- Use when: Conflicts are RARE
- Cost: More retry/rollback overhead
- Benefit: No lock wait times

For a cinema with 60-150 seats per screen and multiple staff booking simultaneously, **conflicts are likely**. Pessimistic locking is the right choice.

---

### Implementation in Python/Flask

```python
def book_seats(showtime_id, seat_ids, customer_name, customer_email):
    conn = get_connection()
    try:
        # STEP 1: Lock showtime row
        with conn.cursor() as cur:
            cur.execute('''
                SELECT * FROM showtimes 
                WHERE id = %s FOR UPDATE
            ''', [showtime_id])
            showtime = cur.fetchone()
            if not showtime:
                raise ValueError('Showtime not found')

        # STEP 2: Lock all selected seat rows
        with conn.cursor() as cur:
            placeholders = ','.join(['%s'] * len(seat_ids))
            cur.execute(f'''
                SELECT id, code, status FROM seats 
                WHERE showtime_id = %s AND id IN ({placeholders})
                FOR UPDATE
            ''', [showtime_id, *seat_ids])
            seats = cur.fetchall()

        # STEP 3: Check no conflicts
        unavailable = [s['code'] for s in seats if s['status'] != 'available']
        if unavailable:
            conn.rollback()
            return 409, {'error': 'Seats unavailable', 'unavailable_seats': unavailable}

        # STEP 4: Calculate pricing
        base_price = showtime['ticket_price'] * len(seats)
        discount = 0.15 if g.user and g.user['role'] == 'customer' else 0
        total_price = base_price * (1 - discount)

        # STEP 5: Create booking
        with conn.cursor() as cur:
            cur.execute('''
                INSERT INTO tickets (user_id, showtime_id, base_price, 
                                    discount_percent, total_price, 
                                    customer_name, customer_email, booking_reference)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ''', [g.user['id'] if g.user else None, showtime_id, base_price,
                  discount*100, total_price, customer_name, customer_email,
                  generate_reference()])
            ticket_id = cur.lastrowid

        # STEP 6: Link seats to ticket
        with conn.cursor() as cur:
            for seat_id in seat_ids:
                cur.execute('''
                    INSERT INTO seat_tickets (ticket_id, seat_id) VALUES (%s, %s)
                ''', [ticket_id, seat_id])

        # STEP 7: Mark seats as booked
        with conn.cursor() as cur:
            placeholders = ','.join(['%s'] * len(seat_ids))
            cur.execute(f'''
                UPDATE seats SET status = 'booked' 
                WHERE id IN ({placeholders})
            ''', seat_ids)

        # STEP 8: Commit all changes (locks released here)
        conn.commit()

        return 201, {'reference': reference, 'total_price': total_price}

    except Exception as e:
        conn.rollback()
        return 500, {'error': str(e)}
    finally:
        conn.close()
```

**Key Points:**
1. `FOR UPDATE` on first row prevents other transactions from modifying
2. All subsequent operations happen while locks are held
3. `conn.commit()` releases all locks atomically
4. If any exception occurs, `conn.rollback()` releases locks and undoes changes

---

## Authentication & JWT Flow

### Registration Flow
```
1. User fills registration form (username, password, email)
2. Frontend validates: password >= 8 chars, valid email format
3. POST /auth/register with credentials
4. Flask backend:
   ├─ Validate username not taken
   ├─ Hash password: PBKDF2-SHA256 with 100k iterations
   ├─ Generate random 16-byte salt
   ├─ Store as: {salt_hex}:{hash_hex}
   ├─ Create user record
   ├─ Generate JWT: sign({user_id, username, role, exp}) with HS256
   └─ Return token to client
5. Frontend stores token in localStorage
6. All subsequent requests include: Authorization: Bearer {token}
```

### Login Flow
```
1. User enters username + password
2. POST /auth/login with credentials
3. Flask backend:
   ├─ Find user by username
   ├─ Retrieve stored password_hash
   ├─ Re-hash submitted password with same salt
   ├─ Compare using hmac.compare_digest (constant-time)
   ├─ If match:
   │  ├─ Generate JWT with 24-hour expiry
   │  └─ Return token
   └─ If no match: return 401
4. Frontend stores token
5. Set UI to authenticated state
```

### Request with Token
```
1. React calls: api.getMovies()
2. api.js adds header: Authorization: Bearer {stored_token}
3. Request sent to nginx -> Flask
4. Flask middleware:
   ├─ Extract token from Authorization header
   ├─ Verify signature using JWT_SECRET (HS256)
   ├─ Check expiry timestamp
   ├─ Decode payload -> {user_id, username, role}
   ├─ Store in g.user (Flask request context)
   └─ Continue to route handler
5. Route checks g.user to determine access level:
   ├─ If route is public: proceed
   ├─ If route requires auth: check g.user exists
   ├─ If route requires staff: check g.user.role == 'staff'
   └─ Return 403 if insufficient permissions
```

---

## Docker Deployment Architecture

### Three Container Setup

**Container 1: MySQL Database**
```dockerfile
FROM mysql:8.0
EXPOSE 3306
VOLUMES:
  - cinema_db_volume:/var/lib/mysql
  - ./sql:/docker-entrypoint-initdb.d
```
- Persistent storage in named volume
- SQL files auto-run on first start
- Port 3306 accessible only to other containers (not host)

---

**Container 2: Flask Backend**
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "run.py"]
EXPOSE 5000
```
- Multi-stage not needed (Python images are slim)
- Port 5000 exposed to other containers + nginx
- Environment variables passed via docker-compose.yml
- Health check: curl /api/health

---

**Container 3: React Frontend + nginx**
```dockerfile
# Build stage
FROM node:20 as builder
WORKDIR /app
COPY package*.json .
RUN npm install
COPY . .
RUN npm run build
# Result: dist/ folder with optimized React build

# Serve stage
FROM nginx:latest
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
```

**Multi-stage benefits:**
- Stage 1: Node.js (200MB) used only for building
- Stage 2: nginx (25MB) contains only the built files
- Final image: ~50MB instead of 300MB+

---

### Networking Between Containers

```
docker-compose.yml defines:
  services:
    db: service name "db"
    server: service name "server"
    client: service name "client"

Docker creates internal DNS:
  - server can reach db as: mysql://db:3306
  - client nginx can proxy to server as: http://server:5000
  - From host: localhost:3306, localhost:5000, localhost:80
```

**nginx.conf proxy config:**
```nginx
upstream api {
  server server:5000;
}

server {
  listen 80;

  location / {
    root /usr/share/nginx/html;
    try_files $uri /index.html;
  }

  location /api/ {
    proxy_pass http://api;
    proxy_set_header Host $host;
    proxy_set_header Authorization $http_authorization;
  }
}
```

This makes:
- `http://localhost/` → serves React (index.html)
- `http://localhost/api/movies` → proxies to `http://server:5000/api/movies`

---

## Performance Considerations

### Current Bottlenecks
1. **Connection per request**: Each request creates new MySQL connection (100-500ms overhead)
2. **No caching**: Showtimes, movies queried every request
3. **No database indexes on common queries**
4. **N+1 queries**: Movie + showtimes requires separate queries

### Optimization Path
1. **Connection pooling**: SQLAlchemy or manual pool (5-10 connections)
2. **Redis caching**: Cache movies (1 hour), showtimes (5 minutes)
3. **Query optimization**: JOIN queries, eager loading
4. **Index analysis**: EXPLAIN ANALYZE on slow queries
5. **Read replicas**: Separate read DB for GET requests

---

## Security Considerations

### Current Implementation
✓ PBKDF2-SHA256 password hashing (100k iterations)
✓ Parameterized SQL queries (no injection)
✓ JWT token validation (HS256 signature)
✓ Role-based access control (staff, customer, guest)
✓ HTTPS-ready (need SSL certificate)

### Gaps for Production
✗ Rate limiting (brute force attacks possible)
✗ CORS validation (should restrict origins)
✗ SQL injection via nested queries (unlikely but possible)
✗ Timing attacks on password comparison (mitigated with hmac.compare_digest)
✗ HTTPS/TLS (must enable in production)


