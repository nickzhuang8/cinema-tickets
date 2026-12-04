API.md - Cinema Tickets API Documentation
# Cinema Tickets - API Documentation

Base URL: `http://localhost/api` (or `http://localhost:5000/api` without nginx)

## Authentication

All protected endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Token Structure (HS256 signed):**
```json
{
  "user_id": 1,
  "username": "admin",
  "role": "staff",
  "exp": 1234567890
}
```

**Roles:**
- `guest` - Anonymous user (no token)
- `customer` - Registered user with discount
- `staff` - Admin with full access

---

## Authentication Endpoints

### POST /auth/register
Create a new customer account.

**Request:**
```json
{
  "username": "john_doe",
  "password": "secure_password_123",
  "email": "john@example.com"
}
```

**Response:** 201 Created
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "role": "customer",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Error:** 400 Bad Request
```json
{
  "error": "Username already exists"
}
```

---

### POST /auth/login
Authenticate and receive JWT token.

**Request:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Response:** 200 OK
```json
{
  "id": 1,
  "username": "admin",
  "role": "staff",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Error:** 401 Unauthorized
```json
{
  "error": "Invalid credentials"
}
```

---

### GET /auth/verify
Verify JWT token validity.

**Headers:** `Authorization: Bearer {token}`

**Response:** 200 OK
```json
{
  "valid": true,
  "user_id": 1,
  "username": "admin",
  "role": "staff"
}
```

**Error:** 401 Unauthorized
```json
{
  "error": "Invalid or expired token"
}
```

---

## Movies Endpoints

### GET /movies
List all active movies.

**Query Parameters:**
- `genre` (optional) - Filter by genre
- `sort` (optional) - Sort by: `title`, `rating`, `release_date`

**Response:** 200 OK
```json
[
  {
    "id": 1,
    "title": "Inception",
    "genre": "Sci-Fi",
    "rating": 8.8,
    "description": "A skilled thief who steals corporate secrets...",
    "release_date": "2010-07-16",
    "duration_minutes": 148,
    "is_active": true
  },
  {
    "id": 2,
    "title": "The Dark Knight",
    "genre": "Action",
    "rating": 9.0,
    "description": "When the menace known as the Joker wreaks...",
    "release_date": "2008-07-18",
    "duration_minutes": 152,
    "is_active": true
  }
]
```

---

### GET /movies/{id}
Get a single movie with all showtimes.

**Response:** 200 OK
```json
{
  "id": 1,
  "title": "Inception",
  "genre": "Sci-Fi",
  "rating": 8.8,
  "description": "A skilled thief...",
  "release_date": "2010-07-16",
  "duration_minutes": 148,
  "is_active": true,
  "showtimes": [
    {
      "id": 5,
      "screen_id": 1,
      "screen_name": "Screen 1",
      "showtime": "2026-11-26 19:00:00",
      "ticket_price": 12.00,
      "available_seats": 142,
      "total_seats": 150,
      "is_sold_out": false
    }
  ]
}
```

**Error:** 404 Not Found
```json
{
  "error": "Movie not found"
}
```

---

### POST /movies (Staff Only)
Create a new movie.

**Headers:** `Authorization: Bearer {staff_token}`

**Request:**
```json
{
  "title": "Oppenheimer",
  "genre": "Drama",
  "rating": 8.5,
  "description": "The story of American scientist J. Robert Oppenheimer...",
  "release_date": "2023-07-21",
  "duration_minutes": 180
}
```

**Response:** 201 Created
```json
{
  "id": 10,
  "title": "Oppenheimer",
  "genre": "Drama",
  "rating": 8.5,
  "is_active": true
}
```

**Error:** 403 Forbidden
```json
{
  "error": "Staff access required"
}
```

---

### PUT /movies/{id} (Staff Only)
Update a movie.

**Headers:** `Authorization: Bearer {staff_token}`

**Request:**
```json
{
  "title": "Oppenheimer",
  "rating": 8.6,
  "description": "Updated description..."
}
```

**Response:** 200 OK
```json
{
  "id": 10,
  "title": "Oppenheimer",
  "rating": 8.6
}
```

---

### DELETE /movies/{id} (Staff Only)
Delete a movie (hard delete).

**Note:** Only succeeds if no confirmed bookings exist for this movie's showtimes.

**Response:** 200 OK
```json
{
  "message": "Movie deleted successfully"
}
```

**Error:** 409 Conflict
```json
{
  "error": "Cannot delete movie with existing bookings"
}
```

---

## Screens Endpoint

### GET /screens
List all cinema screens.

**Response:** 200 OK
```json
[
  {
    "id": 1,
    "name": "Screen 1",
    "rows": 10,
    "seats_per_row": 15,
    "total_seats": 150,
    "is_active": true
  }
]
```

---

### POST /screens (Staff Only)
Create a new screen.

**Request:**
```json
{
  "name": "Screen 4 (IMAX)",
  "rows": 8,
  "seats_per_row": 20
}
```

**Response:** 201 Created
```json
{
  "id": 4,
  "name": "Screen 4 (IMAX)",
  "rows": 8,
  "seats_per_row": 20,
  "total_seats": 160,
  "is_active": true
}
```

---

## Showtimes Endpoints

### GET /showtimes
List all active showtimes.

**Query Parameters:**
- `movie_id` (optional) - Filter by movie
- `screen_id` (optional) - Filter by screen
- `future` (optional) - If `true`, only show showtimes after now

**Response:** 200 OK
```json
[
  {
    "id": 5,
    "movie_id": 1,
    "movie_title": "Inception",
    "screen_id": 1,
    "screen_name": "Screen 1",
    "showtime": "2026-11-26 19:00:00",
    "ticket_price": 12.00,
    "available_seats": 142,
    "total_seats": 150,
    "is_sold_out": false
  }
]
```

---

### POST /showtimes (Staff Only)
Create a new showtime (auto-generates all seat records).

**Request:**
```json
{
  "movie_id": 1,
  "screen_id": 2,
  "showtime": "2026-12-01 20:00:00",
  "ticket_price": 14.00
}
```

**Response:** 201 Created
```json
{
  "id": 10,
  "movie_id": 1,
  "screen_id": 2,
  "showtime": "2026-12-01 20:00:00",
  "ticket_price": 14.00,
  "seats_created": 150
}
```

**Error:** 400 Bad Request
```json
{
  "error": "Showtime must be in the future"
}
```

---

### GET /showtimes/{id}/seats
Get all seats for a showtime (for seat selection UI).

**Response:** 200 OK
```json
{
  "showtime_id": 5,
  "movie_id": 1,
  "movie_title": "Inception",
  "screen_id": 1,
  "rows": 10,
  "seats_per_row": 15,
  "ticket_price": 12.00,
  "seats": [
    {
      "id": 1,
      "code": "A1",
      "row": 0,
      "column": 0,
      "status": "available"
    },
    {
      "id": 2,
      "code": "A2",
      "row": 0,
      "column": 1,
      "status": "booked"
    }
  ]
}
```

---

## Bookings Endpoints

### POST /bookings
Create a new ticket booking (guest or customer).

**Headers:** `Authorization: Bearer {token}` (optional for guests)

**Request:**
```json
{
  "showtime_id": 5,
  "seat_ids": [1, 3, 5],
  "customer_name": "John Doe",
  "customer_email": "john@example.com"
}
```

**Response:** 201 Created
```json
{
  "reference_code": "TKT-A7F9B2C1",
  "showtime_id": 5,
  "movie_title": "Inception",
  "showtime": "2026-11-26 19:00:00",
  "seats_booked": ["A1", "A3", "A5"],
  "quantity": 3,
  "base_price": 12.00,
  "discount_percent": 15,
  "discount_amount": 5.40,
  "total_price": 34.60,
  "customer_name": "John Doe",
  "customer_email": "john@example.com",
  "booked_at": "2026-11-26 13:16:00"
}
```

**Error:** 400 Bad Request (missing fields)
```json
{
  "error": "Missing required field: customer_name"
}
```

**Error:** 409 Conflict (double-booking attempt)
```json
{
  "error": "Selected seats are no longer available",
  "unavailable_seats": ["A1", "A3"]
}
```

---

### GET /bookings
Get all bookings (staff only) or current user's bookings (customer).

**Headers:** `Authorization: Bearer {token}`

**Response:** 200 OK
```json
{
  "bookings": [
    {
      "id": 1,
      "reference_code": "TKT-A7F9B2C1",
      "movie_title": "Inception",
      "showtime": "2026-11-26 19:00:00",
      "seats": ["A1", "A3", "A5"],
      "total_price": 34.60,
      "booked_at": "2026-11-26 13:16:00"
    }
  ],
  "total": 1
}
```

---

### GET /bookings/lookup
Lookup a booking by reference code (guest endpoint, no auth required).

**Query Parameters:**
- `reference` - Booking reference code (e.g., TKT-A7F9B2C1)
- `customer_name` - Customer name (must match)

**Response:** 200 OK
```json
{
  "id": 1,
  "reference_code": "TKT-A7F9B2C1",
  "movie_title": "Inception",
  "showtime": "2026-11-26 19:00:00",
  "seats": ["A1", "A3", "A5"],
  "total_price": 34.60,
  "booked_at": "2026-11-26 13:16:00"
}
```

**Error:** 404 Not Found
```json
{
  "error": "Booking not found"
}
```

---

### DELETE /bookings/{id}
Cancel a booking (by authenticated user or reference code).

**Option 1: By ID (authenticated)**
```
DELETE /bookings/1
Authorization: Bearer {customer_token}
```

**Option 2: By reference (guest)**
```
DELETE /bookings/lookup?reference=TKT-A7F9B2C1&customer_name=John%20Doe
```

**Response:** 200 OK
```json
{
  "message": "Booking cancelled successfully",
  "refund_amount": 34.60,
  "seats_released": ["A1", "A3", "A5"]
}
```

**Error:** 403 Forbidden
```json
{
  "error": "Cannot cancel another user's booking"
}
```

---

## HTTP Status Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | Successful GET, PUT, DELETE |
| 201 | Created | Successful POST (booking, movie, etc.) |
| 400 | Bad Request | Missing field, invalid data type |
| 401 | Unauthorized | Missing or expired token |
| 403 | Forbidden | Insufficient permissions (need staff role) |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Double-booking attempt, seat unavailable |
| 500 | Server Error | Unhandled exception |

---

## Common Response Format

**Success (2xx):**
```json
{
  "data": { ... } or [ ... ],
  "message": "Optional message"
}
```

**Error (4xx, 5xx):**
```json
{
  "error": "Error description",
  "details": "Optional additional info"
}
```

---

## Rate Limiting (Future)

Currently not implemented. When added:
- 100 requests per minute per IP for public endpoints
- 50 requests per minute per user for authenticated endpoints
- 429 Too Many Requests when limit exceeded

---

## Examples with cURL

**Login:**
```bash
curl -X POST http://localhost/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

**Get Movies:**
```bash
curl http://localhost/api/movies
```

**Create Booking (with token):**
```bash
curl -X POST http://localhost/api/bookings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "showtime_id": 5,
    "seat_ids": [1, 3, 5],
    "customer_name": "John Doe",
    "customer_email": "john@example.com"
  }'
```

---

## Webhooks (Future)

Future version will support webhooks for:
- `booking.created`
- `booking.cancelled`
- `showtime.created`
- `movie.deactivated`

