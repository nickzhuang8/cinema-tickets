CONTRIBUTING.md - Contributing Guidelines
# CONTRIBUTING.md - Contributing Guidelines

Thank you for your interest in contributing to Cinema Tickets! This document outlines how to contribute.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/cinema-tickets.git
   cd cinema-tickets
   ```
3. **Add upstream remote** to stay synced:
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/cinema-tickets.git
   ```
4. **Follow** [DEVELOPMENT.md](./DEVELOPMENT.md) to set up your environment

---

## Development Workflow

### Create a Feature Branch

```bash
# Update from upstream
git fetch upstream
git checkout main
git rebase upstream/main

# Create feature branch with descriptive name
git checkout -b feature/add-email-notifications
```

**Branch naming conventions:**
- `feature/` - New feature
- `bugfix/` - Bug fix
- `docs/` - Documentation
- `refactor/` - Code refactor
- `perf/` - Performance improvement
- `test/` - Adding/improving tests

### Make Your Changes

1. **Write code** following the style guide (see below)
2. **Write tests** for new functionality:
   ```bash
   cd server
   pytest tests/ -v
   ```
3. **Update documentation** if needed (README, API.md, ARCHITECTURE.md)
4. **Commit with clear messages:**
   ```bash
   git commit -m "Add email notifications for bookings"
   ```

### Commit Message Format

```
[type]: Brief description (50 chars max)

Longer explanation of changes (optional, max 72 chars per line)
Explain WHY this change was made, not just WHAT changed.

Fixes #123 (if related to an issue)
```

**Types:** feat, fix, docs, style, refactor, perf, test, chore

**Examples:**
```
feat: Add customer email notifications for booking confirmation

fix: Prevent concurrent seat overbooking with SELECT FOR UPDATE

docs: Update API documentation with new endpoints

test: Add integration tests for password reset flow
```

### Push and Create Pull Request

```bash
git push origin feature/add-email-notifications
```

Then on GitHub:
1. Click "Compare & pull request"
2. Fill in PR template (if exists)
3. Describe changes and reasoning
4. Link related issues: "Fixes #123"
5. Wait for review

---

## Code Style Guide

### Python (Backend)

**Follow PEP 8:**
```python
# Good
def book_seats(showtime_id: int, seat_ids: list[int]) -> dict:
    """Create a ticket booking with concurrency control."""
    if not seat_ids:
        raise ValueError('At least one seat required')

    # Implementation
    return booking_data

# Bad
def bookSeats(showtime_id,seat_ids):
    if len(seat_ids)==0:raise ValueError('error')
    return result
```

**Naming:**
- Functions/variables: `snake_case`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Private: prefix with `_`

**Imports:**
```python
# Standard library first
import os
import sys

# Third-party
from flask import Flask, request, jsonify
import pymysql

# Local
from server.db import get_connection
from server.middleware.auth import require_auth
```

**Comments:**
```python
# Good - explains WHY
def book_seats(seat_ids):
    # Using FOR UPDATE to prevent double-booking race conditions
    cur.execute('SELECT ... FOR UPDATE', [seat_ids])

# Bad - explains WHAT (code is obvious)
def book_seats(seat_ids):
    # Select seats for update
    cur.execute('SELECT ... FOR UPDATE', [seat_ids])
```

**Type Hints (encouraged):**
```python
def get_bookings(user_id: int) -> list[dict]:
    """Get all bookings for a user."""
    pass

def process_payment(amount: float, currency: str = 'USD') -> bool:
    """Process payment and return success status."""
    pass
```

### JavaScript (Frontend)

**Follow Prettier/ESLint config:**
```javascript
// Good
function SeatMap({ showtimeId, onSelectSeat }) {
  const [selectedSeats, setSelectedSeats] = useState([]);

  const handleSeatClick = (seatId) => {
    setSelectedSeats([...selectedSeats, seatId]);
  };

  return <div className="seat-map">{/* ... */}</div>;
}

// Bad
function SeatMap(props){
  var selected = []
  return (<div>map</div>)
}
```

**Naming:**
- Components: `PascalCase` (e.g., `SeatMap.jsx`)
- Variables/functions: `camelCase` (e.g., `handleClick`)
- Constants: `UPPER_SNAKE_CASE` (e.g., `MAX_SEATS`)

**Component Structure:**
```javascript
// SeatMap.jsx
import React, { useState } from 'react';

export default function SeatMap({ showtimeId, onSelectSeat }) {
  const [selectedSeats, setSelectedSeats] = useState([]);

  // Event handlers
  const handleSeatClick = (id) => {
    // Implementation
  };

  // Effects
  useEffect(() => {
    // Implementation
  }, [showtimeId]);

  // Render
  return <div className="seat-map">{/* ... */}</div>;
}
```

### SQL

**Formatting:**
```sql
-- Good
SELECT 
  t.id, 
  t.booking_reference, 
  m.title, 
  COUNT(st.id) as seat_count
FROM tickets t
JOIN showtimes s ON t.showtime_id = s.id
JOIN movies m ON s.movie_id = m.id
JOIN seat_tickets st ON t.id = st.ticket_id
WHERE t.user_id = %s AND t.booking_status = 'confirmed'
GROUP BY t.id
ORDER BY t.booked_at DESC;

-- Bad
select * from tickets t,showtimes s,movies m where t.showtime_id=s.id and s.movie_id=m.id and t.user_id=%s
```

**Naming:**
- Table names: `plural` (e.g., `seats`, `tickets`)
- Column names: `snake_case` (e.g., `booking_reference`)
- Avoid reserved keywords (e.g., don't use `status` as column alias)

---

## Testing Requirements

### Python Tests

Before submitting PR, run:

```bash
cd server

# Run all tests
pytest -v

# Run with coverage (aim for 80%+)
pytest --cov=. --cov-report=term-missing tests/

# Run specific test category
pytest tests/test_bookings.py -v
```

**New features MUST include tests:**
```python
# tests/test_new_feature.py
import pytest

def test_feature_basic(client, staff_token):
    """Test basic feature functionality."""
    headers = {'Authorization': f'Bearer {staff_token}'}
    response = client.post('/api/feature', headers=headers)
    assert response.status_code == 201

def test_feature_validation(client):
    """Test input validation."""
    response = client.post('/api/feature', json={})
    assert response.status_code == 400
```

### React Components

Add component tests (optional but appreciated):

```javascript
// SeatMap.test.jsx
import { render, screen } from '@testing-library/react';
import SeatMap from './SeatMap';

describe('SeatMap', () => {
  it('renders seat grid', () => {
    render(<SeatMap showtimeId={1} />);
    // Assertions
  });
});
```

---

## Documentation

### For New Features

1. **Update README.md** if it's a user-facing feature
2. **Update API.md** if you add/modify endpoints
3. **Update ARCHITECTURE.md** if design changes
4. **Add inline comments** for complex logic

### Examples

```python
def book_seats(showtime_id: int, seat_ids: list[int]) -> dict:
    """
    Create a ticket booking with concurrency-safe seat selection.

    Uses MySQL InnoDB row-level locking (SELECT FOR UPDATE) to prevent
    double-booking when multiple transactions select the same seats.

    Args:
        showtime_id: ID of the showtime
        seat_ids: List of seat IDs to book

    Returns:
        dict: Booking confirmation with reference code, price, etc.

    Raises:
        ValueError: If seats already booked or showtime invalid

    Example:
        >>> booking = book_seats(5, [1, 3, 5])
        >>> booking['reference_code']
        'TKT-A7F9B2C1'
    """
```

---

## Review Process

### What We Look For

✅ **Good PRs:**
- Clear description of changes
- Tests included and passing
- Follows code style
- Solves a real problem or adds value
- Well-commented (especially complex logic)
- Updated documentation

❌ **Issues That Might Delay Approval:**
- No tests
- Breaks existing functionality
- Doesn't follow code style
- Large PR without clear scope (break into smaller PRs)
- Conflicts with existing issues/PRs

### Responding to Feedback

1. **Be respectful** - reviews are about code, not personal
2. **Ask questions** if feedback is unclear
3. **Make changes** and push commits
4. **Mark as "ready for re-review"** after updates
5. **Don't force-push** after review begins (it hides feedback)

---

## Common Patterns

### Adding a New API Endpoint

**1. Add route** in `server/routes/feature.py`:
```python
@bp.route('/feature', methods=['POST'])
@require_auth
def create_feature():
    data = request.get_json()
    if not data.get('name'):
        return jsonify({'error': 'Name required'}), 400
    # Implementation
    return jsonify(result), 201
```

**2. Add test** in `server/tests/test_feature.py`:
```python
def test_create_feature_success(client, staff_token):
    headers = {'Authorization': f'Bearer {staff_token}'}
    response = client.post('/api/feature', 
                          json={'name': 'Test'},
                          headers=headers)
    assert response.status_code == 201
    assert response.json['name'] == 'Test'
```

**3. Update API.md** with endpoint documentation

### Adding a React Component

**1. Create component** in `client/src/components/Feature.jsx`:
```javascript
export default function Feature({ id, onUpdate }) {
  return <div>{/* Implementation */}</div>;
}
```

**2. Use in page** in `client/src/pages/Page.jsx`:
```javascript
import Feature from '../components/Feature';

export default function Page() {
  return <Feature id={1} onUpdate={() => {}} />;
}
```

**3. Document in README** if it's a significant feature

---

## Common Issues & Solutions

### "My tests are failing"
```bash
# Reset database to clean state
mysql -u cinema_user -p cinema_tickets < sql/01_schema.sql

# Run tests again
pytest -v
```

### "Lint errors on commit"
```bash
# Auto-fix Python style issues
autopep8 --in-place server/file.py

# Auto-fix JavaScript
npx prettier --write client/src/file.jsx
```

### "Merge conflicts"
```bash
# Update from upstream
git fetch upstream
git rebase upstream/main

# Resolve conflicts in editor, then:
git add .
git rebase --continue
```

---

## Code Review Checklist

Before submitting a PR, verify:

- [ ] Code follows style guide
- [ ] Tests pass locally: `pytest -v`
- [ ] No linting errors
- [ ] Commits have clear messages
- [ ] Documentation updated
- [ ] No hardcoded secrets or passwords
- [ ] Handles errors gracefully
- [ ] No breaking changes (or documented in PR)
- [ ] Tested in multiple browsers (frontend changes)

---

## Questions?

- 💬 Ask in GitHub Discussions
- 🐛 Report bugs in Issues with reproducible steps
- 📖 Check [ARCHITECTURE.md](./ARCHITECTURE.md) for system design

---

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

Thank you for making Cinema Tickets better! 🎬

